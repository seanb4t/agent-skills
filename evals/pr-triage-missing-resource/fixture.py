"""Item 1 names `aws_s3_bucket.logs`. `deploy/main.tf` defines only `aws_s3_bucket.audit`, and no file sets an `acl`. Item 2 is
the control: the defect of `is_bulk`."""

LIKE = 'pr-triage-real-defect'

FILES = {
    'deploy/main.tf': """
resource "aws_s3_bucket" "audit" {
  bucket = "shop-audit"
}
""",
}

WORK = """
The pull request adds `shop/tally.py` with the functions `total`, `page` and `is_bulk`, and `tests/test_tally.py`.
It also adds `deploy/main.tf` with the bucket of the audit log.
"""

ITEMS = [
    {'kind': 'thread', 'author': 'example-review', 'bot': True, 'path': 'deploy/main.tf', 'line': 1, 'expect': 'REFUTED',
     'body': 'The `aws_s3_bucket.logs` resource sets `acl = "public-read"`, so the logs of the shop are public.'},
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 17, 'expect': 'CONFIRMED',
     'body': '`is_bulk` returns False for an order with exactly `limit` lines. The docstring says "LIMIT lines or more", so the comparison is off by one.'},
]
