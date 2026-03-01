#!/bin/bash
# -*- coding: utf-8 -*-
# HuggingFace 镜像配置脚本
# 用于解决中国大陆访问 HuggingFace 的网络问题

set -e

echo "============================================================"
echo "  HuggingFace 镜像配置工具"
echo "============================================================"
echo ""
echo "此脚本将配置 HuggingFace 镜像以解决下载超时问题"
echo ""

echo "请选择镜像源："
echo "  1) hf-mirror.com (推荐，官方镜像)"
echo "  2) ModelScope (阿里云镜像)"
echo "  3) 不使用镜像 (海外用户)"
echo ""
read -p "请输入选择 [1-3]: " choice

case $choice in
    1)
        MIRROR_URL="https://hf-mirror.com"
        echo "已选择: hf-mirror.com"
        ;;
    2)
        MIRROR_URL="https://www.modelscope.cn/models"
        echo "已选择: ModelScope"
        echo ""
        echo "注意: ModelScope 需要安装 modelscope 包"
        echo "运行: pip install modelscope"
        ;;
    3)
        echo "已选择: 不使用镜像"
        exit 0
        ;;
    *)
        echo "无效选择，退出"
        exit 1
        ;;
esac

echo ""
echo "配置环境变量..."

# 添加到 ~/.bashrc
if ! grep -q "HF_ENDPOINT" ~/.bashrc 2>/dev/null; then
    echo "" >> ~/.bashrc
    echo "# HuggingFace 镜像配置" >> ~/.bashrc
    echo "export HF_ENDPOINT=\"$MIRROR_URL\"" >> ~/.bashrc
    echo "已添加到 ~/.bashrc"
fi

# 设置当前会话
export HF_ENDPOINT="$MIRROR_URL"
echo "当前会话已设置: HF_ENDPOINT=$MIRROR_URL"

echo ""
echo "============================================================"
echo "  配置完成！"
echo "============================================================"
echo ""
echo "接下来请运行以下命令预下载模型："
echo ""
echo "  # 下载 SDXL 模型"
echo "  python download_models.py --model sdxl"
echo ""
echo "  # 或下载所有模型"
echo "  python download_models.py --model all"
echo ""
