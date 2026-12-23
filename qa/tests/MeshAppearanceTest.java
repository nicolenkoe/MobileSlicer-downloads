package ru.mobile.slicer;
public class MeshAppearanceTest{
 public static void main(String[] args){
  for(UiPalette p:UiPalette.ALL){int black=MeshAppearance.shaded(0,.56f,false,p.viewport);int l=MeshAppearance.luminance(black),bg=MeshAppearance.luminance(p.viewport);if(Math.abs(l-bg)<55)throw new AssertionError("black contrast "+p.id);}
  if((MeshAppearance.shaded(0,1,true,UiPalette.ALL[3].viewport)&0xffffff)!=0)throw new AssertionError("black on white");
  if(MeshAppearance.budget(true,false)>60000||MeshAppearance.budget(true,true)>8000||MeshAppearance.budget(false,false)!=12000)throw new AssertionError("budget");
  System.out.println("Display-only dark color contrast, light theme and adaptive budget PASS");
 }
}
