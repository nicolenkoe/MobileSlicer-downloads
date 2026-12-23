package ru.mobile.slicer;
final class PrintProfileCheck {
 static String reason(GcodePreview meta,String material,int side){
  if(!"Bambu Lab H2C".equalsIgnoreCase(meta.printer))return "Профиль G-code: "+meta.printer+". Требуется Bambu Lab H2C.";
  if(!material.equalsIgnoreCase(meta.material))return "Материал файла: "+meta.material+". Выбран "+material+".";
  if(!Integer.toString(side).equals(meta.filamentMap))return "Тракт файла: "+meta.filamentMap+". Выбран "+side+".";
  try{double bed=Double.parseDouble(meta.bed),nozzle=Double.parseDouble(meta.nozzle);if(!Double.isFinite(bed)||!Double.isFinite(nozzle)||bed<=0||nozzle<180)throw new NumberFormatException();}catch(Exception e){return "Температуры в G-code не подтверждены.";}
  return null;
 }
}
