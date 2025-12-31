#!/usr/bin/env bash
set -euo pipefail

# MergeLoRA_ViTStage_Stage3_ViTLastNPlugAligner.sh (DEPRECATED)
# 作用：历史 LoRA 合并脚本；当前 Stage3 已改为 full finetune，仅保留归档提示，避免误用
#
# 使用方式（必须先提供 CKPT_DIR）：
#   CKPT_DIR="${HOME}/LoRA_output/Qwen3-VL-4B-ViTStage-S3-ViTLastNPlugAligner-llava-med-zh-60k/.../checkpoint-xxxx" bash "scripts/Ubuntu Scripts/MergeLoRA_ViTStage_Stage3_ViTLastNPlugAligner.sh"
#
# 输出目录（固定）：
#   ${HOME}/LoRA_output/best_models/Qwen3-VL-4B-ViTStage-S3-ViTLastNPlugAligner-llava-med-zh-60k

STAGE_NAME="Qwen3-VL-4B-ViTStage-S3-ViTLastNPlugAligner-llava-med-zh-60k"
CKPT_DIR="${CKPT_DIR:-}"
OUTPUT_DIR="${HOME}/LoRA_output/best_models/${STAGE_NAME}"

if [[ -z "${CKPT_DIR}" ]]; then
  echo "ERROR: 请先设置 CKPT_DIR（指向 checkpoint 目录）。" 1>&2
  exit 2
fi

if [[ ! -d "${CKPT_DIR}" ]]; then
  echo "ERROR: CKPT_DIR 不存在或不是目录：\"${CKPT_DIR}\"" 1>&2
  exit 2
fi

if ! command -v swift >/dev/null 2>&1; then
  echo "ERROR: 未找到 swift 命令，请先安装/激活 ModelScope-Swift 环境。" 1>&2
  exit 127
fi

swift export \
  --ckpt_dir "${CKPT_DIR}" \
  --merge_lora true \
  --safe_serialization true \
  --exist_ok true \
  --output_dir "${OUTPUT_DIR}"
