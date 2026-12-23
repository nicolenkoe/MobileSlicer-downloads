package ru.mobile.slicer;
public class SettingRulesTest {
 public static void main(String[] args)throws Exception{
 if(!SettingRules.get("layer").validate("0,20").equals("0.2"))throw new AssertionError();
 if(!SettingRules.get("preset:H2C:PLA:hotend").validate("220").equals("220"))throw new AssertionError();
 for(String[] row:new String[][]{{"layer","1"},{"walls","1.5"},{"infill","NaN"},{"bed","111"},{"firstSpeed","0"}}){boolean failed=false;try{SettingRules.get(row[0]).validate(row[1]);}catch(java.io.IOException e){failed=true;}if(!failed)throw new AssertionError(row[0]);}
 System.out.println("Setting ranges, normalization and integer validation PASS");
 }
}
