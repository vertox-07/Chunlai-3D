$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
$img=[Drawing.Bitmap]::new(2048,2048)
$g=[Drawing.Graphics]::FromImage($img)
$g.SmoothingMode='AntiAlias'
$g.InterpolationMode='HighQualityBicubic'
$g.TextRenderingHint='AntiAliasGridFit'
function Ink($c) { [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml("#$c")) }
function Panel($x,$y,$w,$h,$r,$b) {
 $path=[Drawing.Drawing2D.GraphicsPath]::new()
 $d=2*$r
 $path.AddArc($x,$y,$d,$d,180,90)
 $path.AddArc(($x+$w-$d),$y,$d,$d,270,90)
 $path.AddArc(($x+$w-$d),($y+$h-$d),$d,$d,0,90)
 $path.AddArc($x,($y+$h-$d),$d,$d,90,90)
 $path.CloseFigure()
 $g.FillPath($b,$path)
 $path.Dispose()
}
function Label($t,$x,$y,$sz,$b,$family='Microsoft YaHei UI',$style='Regular') {
 $f=[Drawing.Font]::new($family,$sz,$style,[Drawing.GraphicsUnit]::Pixel)
 $g.DrawString($t,$f,$b,[single]$x,[single]$y)
 $f.Dispose()
}
$white=Ink F5F7FA
$gold=Ink F3CC88
$hint=Ink B1BDCC
$dark=Ink '101820'
$line=Ink '354253'
Panel 1 1 2046 1022 44 $dark
Label '选择座驾' 65 43 67 $white 'Microsoft YaHei UI' Bold
Label '春来高中    /    车库' 78 143 30 $gold
Label 'V   返回' 1810 81 38 $hint
for($i=0;$i -lt 3;$i++){
 $x=48+656*$i
 $tint=Ink @('FF7C71','BBEB69','69BDFF')[$i]
 Panel $x 232 640 616 24 (Ink '212E3D')
 Panel ($x+37) 281 9 96 4 $tint
 Label @('法拉利','兰博基尼','布加迪')[$i] ($x+63) 258 49 $white 'Microsoft YaHei UI' Bold
 Label @('488 GTB','AVENTADOR SV','CHIRON')[$i] ($x+66) 328 37 $tint 'Segoe UI' Bold
 $g.FillEllipse((Ink '151F2B'),($x+52),622,541,58)
 $car=[Drawing.Image]::FromFile((Join-Path $PSScriptRoot (@('Ferrari488','AventadorSV','Chiron')[$i]+'.png')))
 $g.DrawImage($car,($x+6),381,628,330)
 $car.Dispose()
 $g.FillRectangle($line,($x+42),724,556,2)
 Label @('灵活过弯','快速起步','高速巡航')[$i] ($x+36) 752 34 $hint
 Label '召唤  →' ($x+445) 749 37 $tint 'Microsoft YaHei UI' Bold
}
Label '单击车辆召唤    ·    靠近后按 E 上车    ·    空间不足时转至校园主路' 66 902 36 $hint
$hints=@('V   选车','E   上车      X   开门      V   换车','W/S  前进或倒车      A/D  转向      空格  制动      C  视角      E  下车      V  换车','已停在主路      E  上车      X  开门      V  换车','两侧有障碍，请挪车后再下车','X   关门      E   上车      V   换车')
$widths=@(220,740,1740,990,750,740)
for($i=0;$i -lt 6;$i++){
 $y=1032+$i*120
 Panel 6 $y $widths[$i] 102 26 $dark
 Label $hints[$i] 37 ($y+18) 41 $white
}
for($i=0;$i -lt 10;$i++){
 Label ([string]$i) (128*$i+6) 1760 132 $white 'Consolas' Bold
}
Label 'km/h' 1320 1810 56 $gold 'Segoe UI' Bold
$img.Save((Join-Path $PSScriptRoot 'GarageUI.png'),[Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$img.Dispose()


