#!/usr/bin/env bash
set -euo pipefail

# MergeLoRA_LLMStage.sh
# 作用：将 LLMStage 训练得到的 LoRA 权重合并到基座模型，导出为完整模型目录
#
# 使用方式（必须先提供 CKPT_DIR）：
#   CKPT_DIR="${HOME}/LoRA_output/Qwen3-VL-4B-LLMStage-LoRA-MedMix/.../checkpoint-xxxx" bash "scripts/Ubuntu Scripts/MergeLoRA_LLMStage.sh"
#
# 输出目录（固定）：
#   ${HOME}/LoRA_output/best_models/Qwen3-VL-4B-LLMStage-LoRA-MedMix

CKPT_DIR="${CKPT_DIR:-}"
OUTPUT_DIR="${HOME}/LoRA_output/best_models/Qwen3-VL-4B-LLMStage-LoRA-MedMix"

if [[ -z "${CKPT_DIR}" ]]; then
  echo "ERROR: 请先设置 CKPT_DIR（指向包含 LoRA 权重的 checkpoint 目录）。" 1>&2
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
