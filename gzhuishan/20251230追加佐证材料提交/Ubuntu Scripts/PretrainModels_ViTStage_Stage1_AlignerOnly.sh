# 在服务器上的稳定预训练 PretrainModels_ViTStage_Stage1_AlignerOnly.sh（阶段1：仅微调Aligner）
# 目标：冻结 LLM + ViT，仅训练 Aligner（projector）
# 数据集：llava-med-zh-instruct-60k
# 服务器环境：4-6 L40显卡
STAGE_NAME="Qwen3-VL-4B-ViTStage-S1-AlignerOnly-llava-med-zh-60k"
TRAIN_OUTPUT_DIR="${HOME}/LoRA_output/${STAGE_NAME}"
BEST_MODEL_OUTPUT_DIR="${HOME}/LoRA_output/best_models/${STAGE_NAME}"
BASE_MODEL_DIR="${HOME}/LoRA_output/best_models/Qwen3-VL-4B-LLMStage-LoRA-MedMix"

PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True" \
IMAGE_MAX_TOKEN_NUM=1024 \
VIDEO_MAX_TOKEN_NUM=128 \
FPS_MAX_FRAMES=16 \
NPROC_PER_NODE=5 \
CUDA_VISIBLE_DEVICES=0,1,2,3,4 \
swift sft \
    --max_length 8192 \
    --truncation_strategy left \
    --model "${BASE_MODEL_DIR}" \
    --dataset "${HOME}/pretrain_dataset/llava-med-zh-instruct-60k" \
    --split_dataset_ratio 0.07 \
    --train_type full \
    --torch_dtype bfloat16 \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --attn_impl flash_attn \
    --padding_free true \
    --packing false \
    --learning_rate 5e-5 \
    --aligner_lr 5e-5 \
    --lr_scheduler_type constant_with_warmup \
    --freeze_llm true \
    --freeze_vit true \
    --no_freeze_aligner \
    --gradient_checkpointing true \
    --vit_gradient_checkpointing false \
    --gradient_accumulation_steps 2 \
    --seed 42 \
    --data_seed 42 \
    --eval_strategy steps \
    --eval_steps 1000 \
    --save_strategy steps \
    --save_steps 1000 \
    --metric_for_best_model eval_token_acc \
    --greater_is_better true \
    --load_best_model_at_end true \
    --save_total_limit 2 \
    --logging_steps 5 \
    --warmup_ratio 0.05 \
    --output_dir "${TRAIN_OUTPUT_DIR}" \
    --deepspeed zero2 \
    --dataset_num_proc 2 \
    --dataloader_num_workers 2

# 将 best checkpoint 导出到固定目录（便于后续推理/部署）
RUN_DIR="$(ls -td "${TRAIN_OUTPUT_DIR}"/v* 2>/dev/null | head -n 1)"
if [[ -z "${RUN_DIR}" ]]; then
  RUN_DIR="${TRAIN_OUTPUT_DIR}"
fi
TRAINER_STATE_JSON="${RUN_DIR}/trainer_state.json"
LOGGING_JSONL="${RUN_DIR}/logging.jsonl"

PY_BIN="$(command -v python3 || command -v python || true)"
if [[ -z "${PY_BIN}" ]]; then
  echo "WARN: 未找到 python，可手动使用 swift export 导出 best checkpoint。" 1>&2
else
  if [[ ! -f "${TRAINER_STATE_JSON}" ]]; then
    echo "WARN: 未找到 trainer_state.json：\"${TRAINER_STATE_JSON}\"，尝试从 logging.jsonl 推断 best checkpoint。" 1>&2
  fi

  BEST_CKPT="$("${PY_BIN}" - "${TRAINER_STATE_JSON}" "${LOGGING_JSONL}" <<'PY'
import json
import sys
from pathlib import Path

trainer_state_path = Path(sys.argv[1])
logging_path = Path(sys.argv[2])

def read_trainer_state(path: Path) -> str:
    if not path.is_file():
        return ''
    try:
        with path.open('r', encoding='utf-8') as f:
            state = json.load(f)
        best = state.get('best_model_checkpoint')
        return best if isinstance(best, str) else ''
    except Exception as exc:  # pylint: disable=broad-except
        print(f"WARN: trainer_state.json 解析失败：{exc}", file=sys.stderr)
        return ''

def read_logging_jsonl(path: Path) -> str:
    if not path.is_file():
        return ''
    last_line = ''
    try:
        with path.open('r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    last_line = line
        if not last_line:
            return ''
        record = json.loads(last_line)
        best = record.get('best_model_checkpoint')
        return best if isinstance(best, str) else ''
    except Exception as exc:  # pylint: disable=broad-except
        print(f"WARN: logging.jsonl 解析失败：{exc}", file=sys.stderr)
        return ''

best_ckpt = read_trainer_state(trainer_state_path)
if not best_ckpt:
    best_ckpt = read_logging_jsonl(logging_path)

print(best_ckpt)
PY
)"

  if [[ -n "${BEST_CKPT}" && ! -d "${BEST_CKPT}" && -d "${RUN_DIR}/${BEST_CKPT}" ]]; then
    BEST_CKPT="${RUN_DIR}/${BEST_CKPT}"
  fi

  if [[ -z "${BEST_CKPT}" ]]; then
    echo "WARN: 无法确定 best_model_checkpoint，跳过 best 导出。" 1>&2
  elif [[ ! -d "${BEST_CKPT}" ]]; then
    echo "WARN: best_model_checkpoint 无效：\"${BEST_CKPT}\"，跳过 best 导出。" 1>&2
  else
    mkdir -p "${BEST_MODEL_OUTPUT_DIR}"
    if command -v rsync >/dev/null 2>&1; then
      if ! rsync -a "${BEST_CKPT}/" "${BEST_MODEL_OUTPUT_DIR}/"; then
        echo "ERROR: rsync 复制 \"${BEST_CKPT}\" 失败。" 1>&2
        exit 1
      fi
    else
      if ! cp -a "${BEST_CKPT}/." "${BEST_MODEL_OUTPUT_DIR}/"; then
        echo "ERROR: cp 复制 \"${BEST_CKPT}\" 失败。" 1>&2
        exit 1
      fi
    fi
  fi
fi
