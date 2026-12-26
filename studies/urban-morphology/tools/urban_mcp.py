"""Local stdio MCP. Only the supplied graphs, on loopback."""
from typing import Literal
from mcp.server.fastmcp import FastMCP
from run import ROOT,run,read,check
server=FastMCP('West Quay')
@server.tool()
def compare_blocks()->dict:
    """Return the change in river frontage and indicative floor area."""
    a,b=read(ROOT/'geometry/metrics.json')
    return {'changed_blocks':[k for k in a['wings'] if a['wings'][k]!=b['wings'][k]],
        'widths_m':[a['passage_at_quay_m'],b['passage_at_quay_m']],
        'floor_area_proxy_m2':[a['indicative_floor_area_m2'],b['indicative_floor_area_m2']],
        'difference_m2':b['indicative_floor_area_m2']-a['indicative_floor_area_m2']}
@server.tool()
def check_workflows()->dict:
    """Check graphs against the local ComfyUI node and model lists."""
    return check()
@server.tool()
def run_study(stage:Literal['plates','pair','local','no_depth','flux','street','daylight','material','copper'],seed:int=2407)->dict:
    """Queue a packaged graph locally and save PNGs and a run record. Pair generates two views and a composite. Plates, daylight, street and local use no weights."""
    return run(stage,seed)
@server.tool()
def revise_passage(width_m:int=15)->dict:
    """Move B in one-metre increments. Return plan metrics and an RGB check for a width of 12 to 18 metres."""
    from passage import revise
    return revise(width_m)
if __name__=='__main__':server.run(transport='stdio')

