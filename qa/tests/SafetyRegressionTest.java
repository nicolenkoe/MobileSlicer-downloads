package ru.mobile.slicer;
import org.json.*;
public class SafetyRegressionTest {
 public static void main(String[] args)throws Exception{
  int errors=0;
  if(PrintStart.idle(new PrinterStatus(new JSONObject().put("gcode_state","FAILED")))){System.err.println("FAIL: FAILED without explicit error status must not allow unattended heating or printing");errors++;}
  PrinterStatus.Tray unknown=new PrinterStatus.Tray("0","0","ABS","FFFFFF",null,-1,"");
  if(PrintStart.supportedTray(unknown,"ABS")&&PrintStart.compatibleSide(unknown,2)){System.err.println("FAIL: automatic start must not accept unconfirmed presence and route");errors++;}
  if(errors>0)throw new AssertionError(errors+" blocking safety regressions");
  System.out.println("Safety regressions passed");
 }
}
