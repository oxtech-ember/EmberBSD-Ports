# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Load the selected SDK for profile tests.
from pathlib import Path
import sys
sys.dont_write_bytecode = True
PROFILE = Path(__file__).resolve().parents[1]
CROSS = PROFILE / 'cross'
FILES = PROFILE.parents[1] / 'pkgsrc/lang/llvm/files'
sys.path.insert(0, str(FILES))
from sdk_source import load_sdk
