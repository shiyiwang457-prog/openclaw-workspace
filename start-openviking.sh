#!/bin/bash
# OpenViking Server 启动脚本

export PATH="$HOME/Downloads/OpenViking/openviking/bin:$PATH"
export DYLD_LIBRARY_PATH="$HOME/Downloads/OpenViking/openviking/lib:$DYLD_LIBRARY_PATH"

cd ~/Downloads/OpenViking
python3 -c "
import uvicorn
from openviking.server.app import create_app
import sys

app = create_app()
uvicorn.run(app, host='0.0.0.0', port=1933)
" "$@"
