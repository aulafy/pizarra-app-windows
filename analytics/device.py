"""Select a usable accelerator before processing any video frames."""
def resolve(request, torch):
    if request not in ("auto", "cuda"):
        return request, False
    try:
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA unavailable")
        major, _ = torch.cuda.get_device_capability()
        half = major >= 7 and torch.cuda.get_device_properties(0).total_memory >= 4 * 1024**3
        dtype = torch.float16 if half else torch.float32
        torch.ones((16,16), dtype=dtype, device="cuda").square().sum().item()
        return "cuda", half
    except (RuntimeError, AssertionError, OSError):
        if request == "cuda":
            raise
        return "cpu", False
