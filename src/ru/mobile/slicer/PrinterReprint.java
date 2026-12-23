package ru.mobile.slicer;
import java.io.*;import java.util.zip.*;
final class PrinterReprint{
 final String material;final int side;final String digest;
 PrinterReprint(String mat,int side,String hash){material=mat;this.side=side;digest=hash;}
 static PrinterReprint inspect(File f,PrinterFiles.Entry entry)throws Exception{
  if(entry==null||!entry.printFile()||!entry.path.equals("/"+entry.name)||!PrintStart.safeStoredName(entry.name))throw new IOException("Тестовый запуск поддерживает готовые .gcode.3mf в корне USB с простым именем файла.");
  PrintJob p=PrintJob.inspect(f,entry.name);if(!p.h2c()||!"0.4".equals(p.nozzle)||p.plates.size()!=1||!"Metadata/plate_1.gcode".equals(p.plates.get(0))||p.materials().size()!=1)throw new IOException("Не подтверждены H2C, сопло 0,4, один стол и один материал.");
  String mat=p.materials().iterator().next();if(!java.util.Arrays.asList("PLA","PETG","ABS","ASA","TPU").contains(mat))throw new IOException("Материал не поддерживается");
  GcodePreview meta;try(ZipFile z=new ZipFile(f);InputStream in=z.getInputStream(z.getEntry(p.plates.get(0)))){meta=GcodePreview.metadata(in);ZipEntry info=z.getEntry("Metadata/slice_info.config");if(info!=null){String text=PrintJob.read(z,info,262144);java.util.regex.Matcher tags=java.util.regex.Pattern.compile("(?i)<filament(?:\\s[^>]*)?>").matcher(text);int count=0;while(tags.find())count++;if(count>1)throw new IOException("Несколько катушек в задании; требуется многоцветное сопоставление.");}}
  int side="1".equals(meta.filamentMap)?1:"2".equals(meta.filamentMap)?2:0;if(side==0)throw new IOException("Один физический тракт не подтверждён");String reason=PrintProfileCheck.reason(meta,mat,side);if(reason!=null)throw new IOException(reason);
  validateTemperatures(mat,Double.parseDouble(meta.nozzle),Double.parseDouble(meta.bed));
  return new PrinterReprint(mat,side,PrintStart.md5(f));
 }
 static void validateTemperatures(String mat,double nozzle,double bed)throws IOException{
  // Conservative screening for already-sliced H2C jobs; not a certification of every G-code command.
  int lo=180,hi=300,bedLo=30,bedHi=110;
  switch(mat){case "PLA":lo=180;hi=245;bedHi=75;break;case "PETG":lo=210;hi=275;bedHi=95;break;case "ABS":case "ASA":lo=225;hi=290;bedLo=60;break;case "TPU":lo=190;hi=260;bedHi=85;break;default:throw new IOException("Материал не подтверждён");}
  if(!Double.isFinite(nozzle)||!Double.isFinite(bed)||nozzle<lo||nozzle>hi||bed<bedLo||bed>bedHi)throw new IOException("Температуры задания выходят за проверяемый диапазон материала "+mat+".");
 }
}
