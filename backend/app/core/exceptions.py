class StockScreenerException(Exception):
    """选股系统基础异常"""
    pass


class DataFetchError(StockScreenerException):
    """数据获取异常"""
    def __init__(self, message: str, source: str = None):
        self.message = message
        self.source = source
        super().__init__(self.message)
    
    def __str__(self):
        if self.source:
            return f"数据获取失败 [{self.source}]: {self.message}"
        return f"数据获取失败: {self.message}"


class AnalysisError(StockScreenerException):
    """数据分析异常"""
    def __init__(self, message: str, symbol: str = None):
        self.message = message
        self.symbol = symbol
        super().__init__(self.message)
    
    def __str__(self):
        if self.symbol:
            return f"分析失败 [{self.symbol}]: {self.message}"
        return f"分析失败: {self.message}"


class ConfigError(StockScreenerException):
    """配置错误异常"""
    def __init__(self, message: str, config_key: str = None):
        self.message = message
        self.config_key = config_key
        super().__init__(self.message)
    
    def __str__(self):
        if self.config_key:
            return f"配置错误 [{self.config_key}]: {self.message}"
        return f"配置错误: {self.message}"


class InsufficientDataError(StockScreenerException):
    """数据不足异常"""
    def __init__(self, message: str, symbol: str = None, required_days: int = None):
        self.message = message
        self.symbol = symbol
        self.required_days = required_days
        super().__init__(self.message)
    
    def __str__(self):
        parts = ["数据不足"]
        if self.symbol:
            parts.append(f"[{self.symbol}]")
        parts.append(f": {self.message}")
        if self.required_days:
            parts.append(f" (需要至少{self.required_days}天数据)")
        return "".join(parts)
