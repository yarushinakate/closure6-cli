"""closure6 – пакет для обработки товаров/корзины."""

__version__ = "1.0.0"

from .analyzers import PurchaseAnalyzer
from .pipeline import PurchasePipeline

__all__ = ["PurchaseAnalyzer", "PurchasePipeline", "__version__"]