"""Figure 1: conceptual model of the theoretical framework (no data required)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle
plt.rcParams.update({"font.family":"serif","figure.dpi":100,"savefig.dpi":600,"savefig.bbox":"tight"})

NAVY="#1f3a5f"; RUST="#b5493a"; GREY="#8a8a8a"; BAND="#eaeef3"; CREAM="#f9f3ef"; SOFT="#eef1f5"

fig,ax=plt.subplots(figsize=(7.4,5.3))
ax.set_xlim(0,10); ax.set_ylim(0,7.8); ax.axis("off")

# bands
ax.add_patch(Rectangle((0.15,4.65),9.7,2.95,fc=BAND,ec="none",zorder=0))
ax.plot([0.15,9.85],[4.55,4.55],ls=(0,(6,4)),color=GREY,lw=1.1,zorder=1)
ax.text(0.32,7.42,"LEVEL 2   Classroom and school",fontsize=8.6,color=NAVY,fontweight="bold",va="top")
ax.text(0.32,1.95,"LEVEL 1   Student",fontsize=8.6,color=NAVY,fontweight="bold",va="top")

def box(x,y,w,h,text,fc,ec,fs=10.5,bold=True,tc="black"):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.10,rounding_size=0.10",
                 fc=fc,ec=ec,lw=1.6,zorder=3))
    ax.text(x+w/2,y+h/2,text,ha="center",va="center",fontsize=fs,zorder=4,
            fontweight="bold" if bold else "normal",color=tc,linespacing=1.5)

def arrow(p1,p2,color,lw=1.8,rad=0.0,ls="-"):
    ax.add_patch(FancyArrowPatch(p1,p2,arrowstyle="-|>",mutation_scale=14,lw=lw,
                 color=color,zorder=5,linestyle=ls,
                 connectionstyle=f"arc3,rad={rad}",shrinkA=1,shrinkB=1))

# boxes
box(0.75,5.55,3.15,1.15,"Cognitive activation\n(teacher-reported)",CREAM,RUST)
box(6.55,5.70,3.05,0.85,"Student and school\ncovariates","white",GREY,8.8,False,"#4a4a4a")
box(0.75,2.30,3.15,1.15,"Mathematics\nself-efficacy",SOFT,NAVY)
box(6.55,2.30,3.15,1.15,"Mathematics\nachievement",SOFT,NAVY)

# a path
arrow((2.32,5.55),(2.32,3.45),NAVY)
ax.text(2.14,5.02,"a",fontsize=13,style="italic",color=NAVY,ha="right",va="center",fontweight="bold")

# b path
arrow((3.90,2.88),(6.50,2.88),NAVY)
ax.text(4.45,3.12,"b",fontsize=13,style="italic",color=NAVY,ha="center",fontweight="bold")

# c-prime
arrow((3.90,6.35),(7.35,3.45),RUST,rad=-0.20)
ax.text(6.05,5.28,"c′",fontsize=13,style="italic",color=RUST,ha="center",fontweight="bold")

# moderation onto the b path
arrow((3.55,5.55),(5.55,3.02),RUST,1.7,rad=0.26,ls=(0,(5,2.5)))
ax.add_patch(Circle((5.55,2.88),0.085,fc=RUST,ec=RUST,zorder=6))
ax.text(5.85,4.28,"γ₁₁",fontsize=12,color=RUST,ha="left",va="center",fontweight="bold")
ax.text(5.85,3.82,"cross-level\ninteraction",fontsize=7.8,color=RUST,ha="left",va="center",linespacing=1.3)

# covariates
arrow((8.95,5.70),(8.95,3.45),GREY,1.2,ls=(0,(4,3)))

# competing predictions
ax.add_patch(FancyBboxPatch((0.75,0.30),8.5,1.15,boxstyle="round,pad=0.10,rounding_size=0.08",
             fc="white",ec=GREY,lw=1.0,zorder=3))
ax.text(5.0,1.14,"Competing predictions for the cross-level interaction γ₁₁",
        fontsize=9,fontweight="bold",color=NAVY,ha="center",va="center")
ax.text(2.95,0.66,"Resource amplification:  γ₁₁ > 0",fontsize=8.6,color="#3b4a5a",ha="center",va="center")
ax.text(5.0,0.66,"|",fontsize=9,color=GREY,ha="center",va="center")
ax.text(7.05,0.66,"Compensation:  γ₁₁ < 0",fontsize=8.6,color=RUST,ha="center",va="center")

import pathlib
OUT=pathlib.Path(__file__).resolve().parents[1]/"outputs"/"figures"/"fig1_framework.tiff"
OUT.parent.mkdir(parents=True,exist_ok=True)
fig.savefig(OUT,format="tiff",pil_kwargs={"compression":"tiff_lzw"})
from PIL import Image
with Image.open(OUT) as im:
    rgb=im.convert("RGB")
rgb.save(OUT,compression="tiff_lzw",dpi=(600,600))
print(f"saved {OUT}")
