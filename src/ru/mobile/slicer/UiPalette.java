package ru.mobile.slicer;

/** Original app layout, with four user-selectable palettes. */
final class UiPalette {
 final String id,name,description;
 final int background,card,text,accent,pending,muted,border,selected,raised,onAccent,viewport;
 private UiPalette(String id,String name,String description,int bg,int card,int text,int accent,int pending,int muted,int border,int selected,int raised,int ink,int viewport){
  this.id=id;this.name=name;this.description=description;this.background=bg;this.card=card;this.text=text;this.accent=accent;this.pending=pending;this.muted=muted;this.border=border;this.selected=selected;this.raised=raised;this.onAccent=ink;this.viewport=viewport;
 }
 static final UiPalette[] ALL={
  new UiPalette("bambu","Bambu","Графит · зелёный",0xff111513,0xff232925,0xfff4f7f5,0xff4aee83,0xffe5a4df,0xffa1aaa4,0xff46514a,0xff19382a,0xff202623,0xff0d2317,0xff141917),
  new UiPalette("orca","Orca","Графит · бирюзовый",0xff12181d,0xff232c34,0xfff2f8fb,0xff58d5e6,0xffeca9e0,0xffa6b4bf,0xff485a67,0xff183b46,0xff1e2831,0xff09272c,0xff16212a),
  new UiPalette("prusa","Prusa","Графит · оранжевый",0xff181613,0xff2c2824,0xfff8f6f3,0xffffa349,0xffe9abdf,0xffbcb0a5,0xff625347,0xff48331f,0xff27221e,0xff291505,0xff211d19),
  new UiPalette("light","Светлая","Белый · синий",0xfff2f5f7,0xffffffff,0xff18242c,0xff155d87,0xff8f386f,0xff52616c,0xffc8d2d9,0xffdceef7,0xffe8eef2,0xffffffff,0xffe7eef2)
 };
 static UiPalette find(String id){for(UiPalette p:ALL)if(p.id.equals(id))return p;return ALL[0];}
}
