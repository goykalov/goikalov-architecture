"""Run the MCP demonstration against a local ComfyUI server."""
import asyncio,json,os,sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
async def main():
    params=StdioServerParameters(command=sys.executable,args=[str(Path(__file__).with_name('urban_mcp.py'))],env={**os.environ,'PYTHONUTF8':'1'})
    async with stdio_client(params) as (r,w):
        async with ClientSession(r,w) as client:
            info=await client.initialize()
            print(json.dumps({'protocol':info.protocolVersion,'tools':[o.name for o in (await client.list_tools()).tools]}))
            calls=[('compare_blocks',{}),('check_workflows',{})]
            if len(sys.argv)>1 and sys.argv[1]=='passage':
                calls.append(('revise_passage',{'width_m':int(sys.argv[2]) if len(sys.argv)>2 else 15}))
            elif len(sys.argv)>1:calls.append(('run_study',{'stage':sys.argv[1]}))
            for name,args in calls:
                result=await client.call_tool(name,args)
                if result.isError:raise RuntimeError(result.content[0].text)
                print(json.dumps({name:json.loads(result.content[0].text)}),flush=True)
if __name__=='__main__':asyncio.run(main())

