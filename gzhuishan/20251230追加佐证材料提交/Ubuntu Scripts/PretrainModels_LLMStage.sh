# 在服务器上的稳定预训练 PretrainModels_LLMStage.sh（LLM段）
# 无意外不要修改公开数据集和模型路径please
# 服务器环境：4-6 L40显卡
# 20251215修订：添加断点训练参数
STAGE_NAME="Qwen3-VL-4B-LLMStage-LoRA-MedMix"
TRAIN_OUTPUT_DIR="${HOME}/LoRA_output/${STAGE_NAME}"
BEST_MODEL_OUTPUT_DIR="${HOME}/LoRA_output/best_models/${STAGE_NAME}"

PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True' \
IMAGE_MAX_TOKEN_NUM=1024 \
VIDEO_MAX_TOKEN_NUM=128 \
FPS_MAX_FRAMES=16 \
NPROC_PER_NODE=5 \
CUDA_VISIBLE_DEVICES=0,1,2,3,4 \
swift sft \
    --max_length 8192 \
    --truncation_strategy left \
    --model "${HOME}/models/original/Qwen/Qwen3-VL-4B-Instruct" \
    --dataset "${HOME}/pretrain_dataset/DISC-Med-SFT/DISC-Med-SFT_released.csv" \
              "${HOME}/pretrain_dataset/MedReason_CN" \
              "${HOME}/pretrain_dataset/ReasonMed" \
    --load_from_cache_file false \
    --split_dataset_ratio 0.05 \
    --train_type lora \
    --torch_dtype bfloat16 \
    --num_train_epochs 1 \
    --per_device_train_batch_size 2 \
    --per_device_eval_batch_size 1 \
    --attn_impl flash_attn \
    --padding_free true \
    --packing true \
    --learning_rate 1e-4 \
    --lora_rank 32 \
    --lora_alpha 32 \
    --target_modules all-linear \
    --freeze_vit true \
    --freeze_aligner true \
    --gradient_checkpointing true \
    --vit_gradient_checkpointing false \
    --gradient_accumulation_steps 2 \
    --eval_steps 0.1 \
    --save_steps 0.1 \
    --save_total_limit 2 \
    --logging_steps 5 \
    --warmup_ratio 0.05 \
    --output_dir "${TRAIN_OUTPUT_DIR}" \
    --deepspeed zero2 \
    --dataset_num_proc 2 \
    --dataloader_num_workers 2

# 将 best checkpoint 导出到固定目录（便于后续 ViTStage 使用）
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
      swift export \
        --ckpt_dir "${BEST_CKPT}" \
        --merge_lora true \
        --safe_serialization true \
        --exist_ok true \
        --output_dir "${BEST_MODEL_OUTPUT_DIR}"
  fi
fi

# 下面是可选配置示例：需要时把对应行“接到上面的 swift sft 命令末尾”，并取消注释即可
#
# 如果需要断点继续训练（示例）
#   --resume_from_checkpoint 'output/v1-20251210-140103/checkpoint-15800/' \
#   --output_dir "${HOME}/output/v0-20251216-154123" \
#
# llava-med-zh-instruct-60k 在纯文本格式下不参与预训练（示例：追加到 --dataset 列表中）
#   "${HOME}/pretrain_dataset/llava-med-zh-instruct-60k" \
#
# 华佗数据集相对来讲价值较低（示例：追加到 --dataset 列表中）
#   "${HOME}/pretrain_dataset/huatuo_encyclopedia_qa/train_datasets.jsonl" \
#   "${HOME}/pretrain_dataset/huatuo_encyclopedia_qa/test_datasets.jsonl" \
#   "${HOME}/pretrain_dataset/huatuo_encyclopedia_qa/validation_datasets.jsonl" \
#
# AquilaMed-Instruct 数据集太泛化（示例：替换/单独指定 dataset）
#   --dataset "${HOME}/pretrain_dataset/AquilaMed-Instruct/medical_train_all_v1.json" \
