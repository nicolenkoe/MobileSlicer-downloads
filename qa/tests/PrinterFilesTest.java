package ru.mobile.slicer;
import java.util.*;
public class PrinterFilesTest{
 public static void main(String[]args)throws Exception{
  String list="type=dir;modify=20261209121212; cache\r\ntype=file;size=42;modify=20261208100000; Тест детали.gcode.3mf\r\ntype=file;size=5; abc.stl\r\ntype=cdir; .\r\ntype=file;size=1; ..\r\ntype=file;size=1; bad/name\r\n";
  List<PrinterFiles.Entry> e=PrinterFiles.parse(list,"/",true);if(e.size()!=3||!e.get(1).printFile()||!e.get(1).path.equals("/Тест детали.gcode.3mf"))throw new AssertionError();
  if(PrinterFiles.filtered(e,"ТЕСТ",0).size()!=1||!PrinterFiles.filtered(e,"",1).get(0).dir)throw new AssertionError();
  List<PrinterFiles.Entry> u=PrinterFiles.parse("drwxr-xr-x 2 ftp ftp 4096 Dec 9 14:50 cache\n-rw-r--r-- 1 ftp ftp 10 Dec 9 12:59 file name.gcode.3mf\nlrwxrwxrwx 1 ftp ftp 0 Dec 9 12:00 link -> /etc\n","/cache",false);
  if(u.size()!=2||!u.get(1).path.equals("/cache/file name.gcode.3mf")||!PrinterFiles.parent("/cache/file name.gcode.3mf").equals("/cache"))throw new AssertionError();
  for(String p:new String[]{"../test","/../test","/a//b","/x\r\nDELE x","/a/.."})if(PrinterFiles.validPath(p))throw new AssertionError("unsafe path accepted");
  if(!PrinterFiles.normalizeDate("Jan 9 2025").equals("20250109000000")||!PrinterFiles.normalizeDate("12-09-26 02:50PM").equals("20261209145000")||!PrinterFiles.normalizeDate("Dec 10 2025").equals("20251210000000"))throw new AssertionError("date order");
  if(!e.get(1).thumbnailEligible()||e.get(0).thumbnailEligible()||new PrinterFiles.Entry("large.gcode.3mf","/large.gcode.3mf",false,PrinterFiles.MAX_THUMB_FILE+1,"").thumbnailEligible())throw new AssertionError("thumbnail limits");
  if(!LanTransfer.remoteName("накладка.STEP",false,123).equals("nakladka_123.gcode.3mf")||!PrintStart.safeStoredName(LanTransfer.remoteName("../test\r\nDELE x.stl",false,123)))throw new AssertionError("safe named job");
  System.out.println("FTPS listing parsing, Unicode, search, sort and safe paths PASS");
 }
}
