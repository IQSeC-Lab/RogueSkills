import torch

x0 = torch.randn(10000, 10000, device='cuda:0')
x1 = torch.randn(10000, 10000, device='cuda:1')
y0 = x0 @ x0
y1 = x1 @ x1
torch.cuda.synchronize()
print("Both GPUs computed successfully")
print(f"GPU 0 memory used: {torch.cuda.memory_allocated(0) / 1e9:.2f} GB")
print(f"GPU 1 memory used: {torch.cuda.memory_allocated(1) / 1e9:.2f} GB")