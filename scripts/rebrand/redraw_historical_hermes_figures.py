#!/usr/bin/env python3
"""Redraw three historical Hermes settings examples as five SVG diagrams.

The blog and integrations copies of the configuration and dropdown originals
were byte-identical. This script emits identical diagrams at both paths. These
are conceptual diagrams, not current screenshots or verified integrations.
No model, remote service or original bitmap is used.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import shutil

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from redraw_historical_numeric_figures import BACKGROUND, BLUE, GRID, INK, MUTED, TEAL, VIOLET, save, setup_font

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / 'memoranexus-docs/static/img'


def canvas(title: str):
    fig = plt.figure(figsize=(16, 9), facecolor=BACKGROUND)
    fig.text(.045, .96, 'MEMORANEXUS  /  HISTORICAL INTEGRATION EXAMPLE', color=TEAL,
             weight='bold', fontsize=13.5, va='top')
    fig.text(.045, .895, title, color=INK, weight='bold', fontsize=25, va='top')
    fig.text(.045, .84, 'Historical upstream illustration  ·  Not a screenshot  ·  Current Hermes integration unverified',
             color=MUTED, fontsize=12.5, va='top')
    ax = fig.add_axes([.05, .28, .90, .48])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_axis_off()
    fig.text(.05, .17, 'Field values shown are historical examples, not verified defaults or a live connection.', color=INK, fontsize=11.5)
    fig.text(.05, .125, 'MemoraNexus cloud services are not configured; bank IDs do not replace authentication or authorization.',
             color=TEAL, fontsize=11.5, weight='bold')
    return fig, ax


def card(ax, x, y, width, height, title, lines, *, color=TEAL):
    ax.add_patch(FancyBboxPatch((x,y), width,height, boxstyle='round,pad=0.5,rounding_size=2',
                               linewidth=1.4, edgecolor=GRID, facecolor='white'))
    labels=[ax.text(x+2.5,y+height-7,title,ha='left',va='top',color=color,weight='bold',fontsize=13)]
    for i,line in enumerate(lines):
        labels.append(ax.text(x+2.5,y+height-18-i*8,line,ha='left',va='top',color=INK,fontsize=10.5))
    for label in labels:
        label._mn_bounds=(x,y,width,height)


def arrow(ax,start,end):
    ax.annotate('',xy=end,xytext=start,arrowprops={'arrowstyle':'-|>','color':TEAL,'lw':2,'mutation_scale':14})


def checked_save(fig, path: Path, title: str, description: str, preview: Path | None):
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    for ax in fig.axes:
        for label in ax.texts:
            bounds=getattr(label,'_mn_bounds',None)
            if bounds is None: continue
            x,y,w,h=bounds
            left,bottom=ax.transData.transform((x,y))
            right,top=ax.transData.transform((x+w,y+h))
            box=label.get_window_extent(renderer)
            if box.x0<left-2 or box.x1>right+2 or box.y0<bottom-2 or box.y1>top+2:
                raise ValueError(f'Label exceeds card in {path.name}: {label.get_text()!r}')
    save(fig,path,title,description,preview)


def draw_dropdown(out: Path, preview: Path | None):
    fig,ax=canvas('Historical Hermes memory-provider menu')
    card(ax,1,18,29,70,'1  Memory & Context',[
        'Persistent Memory: on', 'User Profile: on', 'Memory budget: 2200', 'Profile budget: 1375',
    ],color=BLUE)
    card(ax,36,18,29,70,'2  Provider options',[
        'None (selected)', 'Built-in', 'Upstream historical provider', 'Honcho',
    ],color=TEAL)
    card(ax,71,18,28,70,'3  Other settings',[
        'Auto-compression: on', 'Threshold: 0.5', 'Target: 0.2', 'Protected messages: 20',
    ],color=VIOLET)
    arrow(ax,(30,52),(35,52))
    description=('Historical upstream Hermes settings illustration, not a screenshot. Memory & Context shows persistent memory and user profile enabled, '
                 'example memory budget 2200 and profile budget 1375. Provider menu shows none selected, built-in, the upstream provider and Honcho. '
                 'Other example settings are auto-compression on, threshold 0.5, target 0.2 and 20 protected messages. '
                 'Current Hermes integration is unverified, cloud services are not configured, and bank selection is not authorization.')
    checked_save(fig,out/'integrations/hermes-desktop-dropdown-brand.svg','Historical Hermes memory-provider menu',description,preview)
    shutil.copyfile(out/'integrations/hermes-desktop-dropdown-brand.svg',out/'blog/hermes-desktop-provider-dropdown-brand.svg')


def draw_config(out: Path, preview: Path | None):
    fig,ax=canvas('Historical provider configuration fields')
    card(ax,2,17,45,71,'Provider settings: historical example',[
        'Mode: Cloud (upstream only)', 'API key: masked; no value shown', 'API URL: historical endpoint omitted',
        'Bank ID: hermes-desktop', 'Recall budget: mid',
    ],color=BLUE)
    card(ax,58,28,40,49,'What the source described',[
        'Choose mode and endpoint', 'Set credentials if required', 'Select a bank and budget', 'Save the settings',
    ],color=TEAL)
    arrow(ax,(47,53),(57,53))
    description=('Historical upstream Hermes provider configuration illustration, not a screenshot. The example showed Cloud mode for the upstream service, '
                 'a masked API key, an upstream API URL, bank ID hermes-desktop, recall budget mid and Save. No key or endpoint is reproduced. '
                 'MemoraNexus cloud is not configured; current Hermes compatibility and authorization must be verified separately.')
    checked_save(fig,out/'integrations/hermes-desktop-config-panel-brand.svg','Historical Hermes provider fields',description,preview)
    shutil.copyfile(out/'integrations/hermes-desktop-config-panel-brand.svg',out/'blog/hermes-desktop-config-panel-brand.svg')


def draw_bot(out: Path, preview: Path | None):
    fig,ax=canvas('Historical per-agent memory settings')
    card(ax,1,18,29,70,'Applies to: example',[
        'default', 'integrations-agent', 'integrations-dev', 'A selected profile scope',
    ],color=BLUE)
    card(ax,36,18,30,70,'Memory settings',[
        'Persistent Memory / User Profile', 'Memory budget: 2200', 'Profile budget: 1375', 'Upstream provider selected',
    ],color=TEAL)
    card(ax,72,18,27,70,'Provider fields',[
        'Cloud (upstream only)', 'API key / URL omitted', 'Bank ID: hermes-desktop', 'Recall budget: mid',
    ],color=VIOLET)
    arrow(ax,(30,52),(35,52))
    arrow(ax,(66,52),(71,52))
    description=('Historical Hermes Bot Mode settings illustration, not a screenshot. The scope selector listed default, integrations-agent and integrations-dev. '
                 'The example showed memory budget 2200, profile budget 1375 and the upstream provider, with its cloud mode, masked key, omitted endpoint, '
                 'bank ID hermes-desktop and recall budget mid. Scope and bank IDs do not replace authentication or authorization; current integration is unverified.')
    checked_save(fig,out/'blog/hermes-bot-mode-memory-settings-brand.svg','Historical Hermes per-agent memory settings',description,preview)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=DEFAULT_OUT)
    parser.add_argument('--preview-dir',type=Path)
    args=parser.parse_args()
    for subdir in ('blog','integrations'):
        (args.output_dir/subdir).mkdir(parents=True,exist_ok=True)
    setup_font()
    draw_dropdown(args.output_dir,args.preview_dir)
    draw_config(args.output_dir,args.preview_dir)
    draw_bot(args.output_dir,args.preview_dir)
    print('Rendered three historical Hermes diagrams at five referenced paths.')


if __name__=='__main__':
    main()
