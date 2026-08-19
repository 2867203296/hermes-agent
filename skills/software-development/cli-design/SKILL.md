---
name: cli-design
description: CLI设计：Click/Typer/argparse、进度条、彩色输出、交互式.
triggers:
  - CLI / 命令行工具
  - Click / Typer / argparse
  - 进度条 / 彩色输出
---

# CLI 设计

## 工具选型

```
简单脚本 → argparse（标准库）
中等CLI  → Click（装饰器风格）
现代CLI  → Typer（类型注解，基于Click）
超复杂   → argparse + 手动分派
```

## Typer（推荐，最现代）

```python
import typer

app = typer.Typer()

@app.command()
def hello(name: str = "World", count: int = 1):
    """向某人问好"""
    for _ in range(count):
        typer.echo(f"Hello {name}!")

@app.command()
def process(input_file: str, output: str = "output.txt"):
    """处理文件"""
    typer.echo(f"Processing {input_file} -> {output}")

if __name__ == "__main__":
    app()
```

```bash
python cli.py hello --name 郑鑫 --count 3
python cli.py process data.csv -o result.json
```

## Click

```python
import click

@click.group()
def cli():
    pass

@cli.command()
@click.option('--name', default='World', help='名字')
@click.option('--count', default=1, help='次数')
def hello(name, count):
    for _ in range(count):
        click.echo(f'Hello {name}!')

@cli.command()
@click.argument('input_file')
@click.option('-o', '--output', default='output.txt')
def process(input_file, output):
    click.echo(f'Processing {input_file} -> {output}')
```

## 进度条

```python
from rich.progress import Progress
import time

with Progress() as progress:
    task = progress.add_task("[cyan]Processing...", total=100)
    for i in range(100):
        time.sleep(0.02)
        progress.update(task, advance=1)

# 或者用 tqdm（最简单）
from tqdm import tqdm
for item in tqdm(items, desc="处理中"):
    process(item)
```

## 彩色输出（Rich）

```python
from rich.console import Console
from rich.table import Table

console = Console()
console.print("[green]成功![/green]")
console.print("[red]错误![/red]")
console.print("[bold yellow]警告![/bold yellow]")

# 表格
table = Table(title="用户列表")
table.add_column("ID")
table.add_column("姓名")
table.add_row("1", "郑鑫")
console.print(table)
```

## CLI 设计原则

```
1. 默认行为合理（不加参数也能跑）
2. --help 清晰完整
3. 错误信息友好（不是堆栈）
4. 进度可观测（进度条/日志）
5. 可组合（管道 | 重定向）
6. 幂等（重复跑不出错）
```
