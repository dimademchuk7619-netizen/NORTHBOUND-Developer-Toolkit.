"""Usage and explicit-rate cost estimation helpers."""
from .ai import estimate_cost
def usage_cost(input_tokens:int,output_tokens:int,input_rate:float=0,
               output_rate:float=0)->float:
    return estimate_cost(input_tokens,output_tokens,input_rate,output_rate)
