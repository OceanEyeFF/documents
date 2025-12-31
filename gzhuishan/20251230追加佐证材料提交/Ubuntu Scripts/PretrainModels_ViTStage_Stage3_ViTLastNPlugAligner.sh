# 在服务器上的稳定预训练 PretrainModels_ViTStage_Stage3_ViTLastNPlugAligner.sh（阶段3：解冻ViT末层 + 联合微调ViT+Aligner）
# 目标：冻结 LLM；Aligner 参与训练；ViT 仅解冻最后 N 层参与训练
# 数据集：llava-med-zh-instruct-60k
#
# 重要：你需要先确定“ViT各层参数名”的前缀，再把 --trainable_parameters_regex 填正确喵～
# 推荐做法（不改代码就能查到）：
#   1) 在模型目录下找 `model.safetensors.index.json`（或 *.index.json）
#   2) 里面的 weight_map keys 就是参数名，用它来写正则
# 你的配置里 vision_config.depth=24，最后2层通常是 22/23（如果是 0-index）。
# 如果训练日志显示 ViT 没有参与训练（trainable 参数异常少），说明前缀不匹配，需要按你的参数名前缀调整。
#
# 断点续训（可选：把 checkpoint 路径改成你真实的阶段3输出，并把该行追加到 swift sft 命令末尾）
#   --resume_from_checkpoint "${HOME}/LoRA_output/Qwen3-VL-4B-ViTStage-S3-ViTLastNPlugAligner-llava-med-zh-60k/v0-20251223-094856/checkpoint-xxxx" \
#
# 服务器环境：4-6 L40显卡
# ⚠️ 每次更换 BASE_MODEL_DIR 后，务必先检查 "${BASE_MODEL_DIR}/model.safetensors.index.json"，
#    确认 Vision/Aligner 层的真实前缀，并同步调整 --trainable_parameters_regex。
#    若 trainable 参数异常少，请利用 index.json 或 weight_map 重新校验正则。
STAGE_NAME="Qwen3-VL-4B-ViTStage-S3-ViTLastNPlugAligner-llava-med-zh-60k"
TRAIN_OUTPUT_DIR="${HOME}/LoRA_output/${STAGE_NAME}"
BEST_MODEL_OUTPUT_DIR="${HOME}/LoRA_output/best_models/${STAGE_NAME}"
BASE_MODEL_DIR="${HOME}/LoRA_output/best_models/Qwen3-VL-4B-ViTStage-S2-LLMTopNPlugAligner-llava-med-zh-60k"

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
  --num_train_epochs 1 \
  --per_device_train_batch_size 2 \
  --per_device_eval_batch_size 1 \
  --attn_impl flash_attn \
  --padding_free true \
  --packing false \
  --learning_rate 1e-5 \
  --vit_lr 5e-6 \
  --aligner_lr 5e-5 \
  --lr_scheduler_type cosine \
  --freeze_llm true \
  --no_freeze_vit \
  --no_freeze_aligner \
  --freeze_parameters_ratio 1 \
  --trainable_parameters_regex '(aligner|mm_projector|projector|connector|(visual|vision|vision_tower).*(blocks[.](22|23)[.]|layers[.](22|23)[.]))' \
  --gradient_checkpointing true \
  --vit_gradient_checkpointing false \
  --gradient_accumulation_steps 2 \
  --seed 42 \
  --data_seed 42 \
  --eval_strategy steps \
  --eval_steps 0.1 \
  --save_strategy steps \
  --save_steps 0.1 \
  --metric_for_best_model eval_token_acc \
  --greater_is_better true \
  --load_best_model_at_end true \
  --save_total_limit 2 \
  --logging_steps 5 \
  --warmup_ratio 0.12 \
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
