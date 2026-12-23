package ru.mobile.slicer;
import java.io.IOException;
import java.util.*;
import org.json.*;
/** Validated same-material multi-colour plan for on-device experimental H2C slicing. */
final class ColorSlicePlan{
 final String material;final String[] palette;final int[] filaments;
 private ColorSlicePlan(String mat,String[] colors,int[] ids){material=mat;palette=colors;filaments=ids;}
 static ColorSlicePlan from(ColorPlan plan,String currentMaterial,int side,boolean h2c,int objects)throws IOException{
  if(!h2c||side!=2)throw new IOException("Цветная тестовая нарезка требует H2C, правый тракт Vortek, сопло 0,4 мм.");
  if(objects<2||objects>100||plan.colors.length!=objects)throw new IOException("Нужно минимум два отдельных объекта.");
  LinkedHashMap<String,Integer> slots=new LinkedHashMap<>();int[] ids=new int[objects];
  for(int i=0;i<objects;i++){
   String color=plan.colors[i],mat=plan.materials[i];
   if(!ColorPlan.valid(color,mat))throw new IOException("Назначьте цвет каждому объекту.");
   if(!currentMaterial.equals(mat))throw new IOException("Пока только разные цвета одного материала ("+currentMaterial+").");
   color=color.toUpperCase(Locale.ROOT);Integer n=slots.get(color);if(n==null){n=slots.size()+1;slots.put(color,n);}ids[i]=n;
  }
  if(slots.size()<2||slots.size()>4)throw new IOException("Тестовый режим: 2–4 разных цвета.");
  return new ColorSlicePlan(currentMaterial,slots.keySet().toArray(new String[0]),ids);
 }
 JSONArray paletteJson(){JSONArray a=new JSONArray();for(String c:palette)a.put("#"+c);return a;}
 JSONArray slotsJson(){JSONArray a=new JSONArray();for(int i:filaments)a.put(i);return a;}
}
