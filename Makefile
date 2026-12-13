
.PHONY: help install clean build lint format format-check typecheck test check

.DEFAULT_GOAL := help

help: ## 显示帮助信息
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	awk 'BEGIN {FS = ":.*?## "}; {printf "  make %-15s %s\n", $$1, $$2}'

install: ## 安装项目及开发依赖
	uv sync --group dev

clean: ## 清理构建产物和缓存
	rm -rf dist/ build/ *.egg-info/
	rm -rf .pytest_cache/ .mypy_cache/ .ruff_cache/ .coverage htmlcov/
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +

build: clean ## 构建 Python 安装包
	uv build

lint: ## Ruff 代码规范检查
	uv run ruff check .

format: ## 自动格式化代码并修复规范问题
	uv run ruff format .
	uv run ruff check . --fix

format-check: ## 检查代码格式
	uv run ruff format --check .

typecheck: ## Mypy 静态类型检查
	uv run mypy src/

test: ## 执行单元测试
	uv run pytest

check: lint format-check typecheck test ## 执行全部检查
