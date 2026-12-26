"""Midnight Ledger — high-contrast navy, teal and amber dashboard palette."""
import streamlit as st
INK="#102630";SURFACE="#18343F";RAISED="#254650";TEXT="#F2F7F6";MUTED="#B8CDD0";BORDER="#41616A"
AMBER="#C78818";CONTROL="#356FA8";FREE="#C78818";POS="#0D826D";NEG="#C94D49"
def chart(fig,height=320):
    light=st.session_state.get("light_theme",True)
    bg="#F7FAFA" if light else INK
    text="#17333D" if light else TEXT
    muted="#435A63" if light else MUTED
    grid="#D7E3E5" if light else BORDER
    hover="#FFFFFF" if light else RAISED
    fig.update_layout(height=height,paper_bgcolor=bg,plot_bgcolor=bg,font=dict(family="Arial, sans-serif",color=text,size=16),
                      margin=dict(l=12,r=12,t=18,b=18),hoverlabel=dict(bgcolor=hover,font_color=text),
                      legend=dict(orientation="h",y=1.08,font=dict(color=text,size=16)),
                      xaxis=dict(gridcolor=grid,zerolinecolor=muted,tickfont=dict(color=text,size=15),title_font=dict(color=text,size=16)),
                      yaxis=dict(gridcolor=grid,zerolinecolor=muted,tickfont=dict(color=text,size=15),title_font=dict(color=text,size=16)))
    return fig
