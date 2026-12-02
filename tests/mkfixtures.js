const {PDFDocument,StandardFonts}=require('/usr/lib/node_modules/pdf-lib');const fs=require('fs');
(async()=>{for(const [n,pg] of [['A',3],['B',2],['C',5]]){const d=await PDFDocument.create();const f=await d.embedFont(StandardFonts.Helvetica);
for(let i=1;i<=pg;i++){const p=d.addPage([300+ (i%2)*100,400]);p.drawText(`Doc ${n} page ${i}`,{x:30,y:300,size:20,font:f})}
fs.writeFileSync(n+'.pdf',await d.save())}})();
