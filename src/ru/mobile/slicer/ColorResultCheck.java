package ru.mobile.slicer;
import java.io.IOException;
import java.util.*;
final class ColorResultCheck{
 static void verify(GcodePreview p,ColorSlicePlan expected)throws IOException{
  if(!"Bambu Lab H2C".equalsIgnoreCase(p.printer))throw new IOException("Профиль цветного G-code не подтверждён.");
  if(!Arrays.equals(p.filamentColors,expected.palette))throw new IOException("Палитра G-code не совпала с назначенными цветами.");
  if(p.unexpectedTool||p.toolMask!=((1<<expected.palette.length)-1)||p.modelToolMask!=((1<<expected.palette.length)-1))throw new IOException("Не подтверждены реальные траектории всех назначенных цветов.");
  String[] materials=p.material.split("[;,]"),sides=p.filamentMap.split("[;,]");
  if(materials.length!=expected.palette.length||sides.length!=expected.palette.length)throw new IOException("Движок не подтвердил число материалов/трактов.");
  for(String m:materials)if(!expected.material.equals(m.trim().replace("\"","")))throw new IOException("Материал цветного задания не совпал.");
  for(String s:sides)if(!"2".equals(s.trim()))throw new IOException("Физический тракт цветного задания не подтверждён.");
 }
}
