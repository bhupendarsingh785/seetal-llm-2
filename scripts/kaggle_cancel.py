#!/usr/bin/env python3
"""kaggle_cancel.py — queued kernel session cancel karo (Kaggle SDK se).

    python3 scripts/kaggle_cancel.py 2      # session id (= version number)
Kaggle API: POST /api/v1/kernels/cancel-session/{kernel_session_id}
"""
from __future__ import annotations

import sys


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: kaggle_cancel.py <kernel_session_id>")
        return 2
    sid = int(sys.argv[1])
    from kaggle.api.kaggle_api_extended import KaggleApi
    from kagglesdk.kernels.services.kernels_api_service import ApiCancelKernelSessionRequest

    api = KaggleApi()
    api.authenticate()
    client = api.build_kaggle_client()
    req = ApiCancelKernelSessionRequest()
    req.kernel_session_id = sid
    try:
        resp = client.kernels.kernels_api_client.cancel_kernel_session(req)
        print("cancel response:", resp.to_dict() if hasattr(resp, "to_dict") else resp)
    except Exception as e:
        print("cancel error:", str(e)[:300])
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
