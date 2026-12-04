import asyncio
import socket
import subprocess
import sys
import time

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client

from src import mcp_server as server


def test_direct_tools():
    assert server.audit_draf_indonesia('Atlet menjalani protokol latihan.')['status_audit'] == 'lolos'
    assert 'error' in server.audit_draf_indonesia('')
    assert 'error' in server.validasi_kerangka_proposisi([])
    assert 'error' in server.validasi_kerangka_proposisi([None])


def test_cli_alias_and_invalid(monkeypatch, capsys):
    recorded = []
    monkeypatch.setattr(server.mcp, 'run', lambda **kw: recorded.append(kw['transport']))
    assert server.main(['--transport', 'http', '--port', '8011', '--path', '/custom']) == 0
    assert server.mcp.settings.port == 8011 and server.mcp.settings.streamable_http_path == '/custom'
    assert server.main(['--transport', 'streamable-http']) == 0
    assert server.main([]) == 0
    assert recorded == ['streamable-http', 'streamable-http', 'stdio']
    for args in (['--transport', 'sse'], ['--transport', 'http', '--port', '0'],
                 ['--transport', 'http', '--host', '0.0.0.0'], ['--path', '/other']):
        with pytest.raises(SystemExit):
            server.main(args)
    assert capsys.readouterr().out == ''


def test_stdio_integration():
    async def check():
        params = StdioServerParameters(command=sys.executable, args=['-m', 'src.mcp_server'])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = await session.list_tools()
                assert {t.name for t in tools.tools} == {'validasi_kerangka_proposisi', 'audit_draf_indonesia'}
                result = await session.call_tool('audit_draf_indonesia', {'draf_markdown': 'Atlet menjalani protokol latihan.'})
                assert not result.isError
                assert 'lolos' in str(result.content)
    asyncio.run(check())


def test_http_integration():
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    process = subprocess.Popen([sys.executable, '-m', 'src.mcp_server', '--transport', 'http', '--port', str(port)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for _ in range(50):
            with socket.socket() as check:
                if check.connect_ex(('127.0.0.1', port)) == 0:
                    break
            if process.poll() is not None:
                pytest.fail('Server HTTP berhenti sebelum siap')
            time.sleep(0.1)
        else:
            pytest.fail('Server HTTP tidak siap')

        async def verify():
            async with streamable_http_client(f'http://127.0.0.1:{port}/mcp') as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    assert {t.name for t in (await session.list_tools()).tools} == {'validasi_kerangka_proposisi', 'audit_draf_indonesia'}
                    result = await session.call_tool('audit_draf_indonesia', {'draf_markdown': 'Atlet berlatih.'})
                    assert not result.isError
        asyncio.run(verify())
    finally:
        process.terminate()
        process.communicate(timeout=10)


def test_cli_help():
    process = subprocess.run([sys.executable, '-m', 'src.mcp_server', '--help'], capture_output=True, text=True, timeout=20)
    assert process.returncode == 0 and '--transport' in process.stdout
