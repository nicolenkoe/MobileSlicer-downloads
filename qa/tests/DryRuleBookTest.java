package ru.mobile.slicer;
public class DryRuleBookTest {
 public static void main(String[] args){
 DryRuleBook<String> b=new DryRuleBook<>();b.select("printer 1");b.arm("0","ABS");b.arm("128","PLA");if(b.ids().size()!=2)throw new AssertionError();
 b.select("printer 1");b.arm("0","PETG");if(b.ids().size()!=2||!b.values().contains("PETG"))throw new AssertionError("same printer keeps other arm");
 b.cancel("128");if(!b.ids().contains("0")||b.ids().size()!=1)throw new AssertionError("cancel unit only");
 b.select("printer 2");if(!b.ids().isEmpty())throw new AssertionError("no rules cross printer identity");
 b.arm("0","PLA");b.clear();if(!b.ids().isEmpty())throw new AssertionError("connection loss clears rules");
 System.out.println("Independent per-AMS one-shot rules and printer isolation PASS");
 }
}
