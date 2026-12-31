"""Hardware recommendations for the target Intel laptop."""
def recommended_runtime()->dict[str,int|str]:
    return {"workers":4,"memory_limit_mb":4096,"max_files":50000,
            "target":"Intel Core i5-13420H / Intel UHD / 16 GB RAM",
            "note":"Conservative parallelism and memory cap for responsive local analysis"}
