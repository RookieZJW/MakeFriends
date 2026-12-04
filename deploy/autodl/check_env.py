"""检查云端推理环境（torch 是否可用 CUDA）。"""
import torch

print("torch", torch.__version__)
print("cuda available", torch.cuda.is_available())
print("torch cuda version", torch.version.cuda)
if torch.cuda.is_available():
    print("device", torch.cuda.get_device_name(0))
    print("capability", torch.cuda.get_device_capability(0))
    print("mem", torch.cuda.mem_get_info())
