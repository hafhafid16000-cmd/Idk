using ACadSharp; using ACadSharp.IO; using System; using System.IO; using System.Linq;
// usage : dxf2dwg in.dxf out.dwg AC1018|AC1032   ou   dxf2dwg --read f.dwg
if(args[0]=="--read"){
  int n=0; using var r=new DwgReader(args[1],(s,e)=>{ if(e.NotificationType!=NotificationType.None && n++<15) Console.WriteLine(e.NotificationType+": "+e.Message); });
  var d=r.Read(); Console.WriteLine($"READ {d.Header.Version} entites={d.Entities.Count()} calques={d.Layers.Count()} blocs={d.BlockRecords.Count()} layouts={d.Layouts.Count()}");
  foreach(var g in d.Entities.GroupBy(e=>e.ObjectName).OrderByDescending(g=>g.Count())) Console.WriteLine($"  {g.Key} {g.Count()}");
  return; }
int m=0; CadDocument doc;
using(var r=new DxfReader(args[0],(s,e)=>{ if(e.NotificationType!=NotificationType.None && m++<15) Console.WriteLine("DXF "+e.NotificationType+": "+e.Message); })) doc=r.Read();
Console.WriteLine($"DXF lu : {doc.Entities.Count()} entites, {doc.Layers.Count()} calques, {doc.BlockRecords.Count()} blocs, {doc.Layouts.Count()} presentations");
doc.Header.Version=Enum.Parse<ACadVersion>(args[2]);
int w=0; using(var wr=new DwgWriter(args[1],doc)){ wr.OnNotification+=(s,e)=>{ if(e.NotificationType!=NotificationType.None && w++<15) Console.WriteLine("DWG "+e.NotificationType+": "+e.Message); }; wr.Write(); }
Console.WriteLine($"DWG ecrit {new FileInfo(args[1]).Length/1e6:F1} Mo  notifications={w}");
