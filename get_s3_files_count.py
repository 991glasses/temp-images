"""统计 S3 指定前缀下的文件数量与总大小。

用法:
    python -m kiro.count_s3_files
    python -m kiro.count_s3_files --prefix "user-prompt-logs/AWSLogs/161150462745/KiroLogs/GenerateAssistantResponse/us-east-1/2026/04/23/"
    python -m kiro.count_s3_files --bucket it-ai-kiro-bucket --prefix "xxx/" --list

默认统计:
    s3://it-ai-kiro-bucket/user-prompt-logs/AWSLogs/161150462745/KiroLogs/GenerateAssistantResponse/us-east-1/2026/04/23/
"""
import argparse
import os
import sys

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))
except ImportError:
    pass

from common.aws_config import create_aws_session


DEFAULT_BUCKET = "it-ai-kiro-bucket"
DEFAULT_PREFIX = "user-prompt-logs/AWSLogs/161150462745/KiroLogs/GenerateAssistantResponse/us-east-1/2026/04/23/"


def _human(num_bytes: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    n = float(num_bytes)
    for u in units:
        if n < 1024 or u == units[-1]:
            return f"{n:.2f} {u}"
        n /= 1024


def count_files(bucket: str, prefix: str, region: str = "us-east-1",
                list_files: bool = False) -> tuple:
    """返回 (文件数, 总字节数)。list_files=True 时打印每个文件 key+size。"""
    session = create_aws_session(region=region)
    s3 = session.client("s3")
    paginator = s3.get_paginator("list_objects_v2")

    file_count = 0
    total_bytes = 0
    for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
        contents = page.get("Contents") or []
        for obj in contents:
            key = obj["Key"]
            # 跳过"目录占位符"（key以/结尾、size=0）
            if key.endswith("/") and obj["Size"] == 0:
                continue
            file_count += 1
            total_bytes += obj["Size"]
            if list_files:
                print(f"  {key}  ({_human(obj['Size'])})")
    return file_count, total_bytes


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="统计 S3 指定前缀下的文件数量")
    p.add_argument("--bucket", default=DEFAULT_BUCKET, help=f"S3 存储桶（默认 {DEFAULT_BUCKET}）")
    p.add_argument("--prefix", default=DEFAULT_PREFIX, help="S3 前缀（含末尾/）")
    p.add_argument("--region", default="us-east-1", help="AWS 区域")
    p.add_argument("--list", action="store_true", help="同时打印每个文件 key 与大小")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    print("=" * 60)
    print(f"Bucket : {args.bucket}")
    print(f"Prefix : {args.prefix}")
    print(f"Region : {args.region}")
    print(f"S3 URI : s3://{args.bucket}/{args.prefix}")
    print("=" * 60)

    cnt, total = count_files(args.bucket, args.prefix, region=args.region, list_files=args.list)

    print("-" * 60)
    print(f"文件数量 : {cnt}")
    print(f"总大小   : {_human(total)}  ({total} bytes)")
    print("-" * 60)


if __name__ == "__main__":
    sys.exit(main())