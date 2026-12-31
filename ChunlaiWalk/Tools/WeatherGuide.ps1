$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$img=[System.Drawing.Bitmap]::new(2048,2048)
$g=[System.Drawing.Graphics]::FromImage($img)
$g.SmoothingMode='AntiAlias'
$g.TextRenderingHint='AntiAliasGridFit'
$font=[System.Drawing.Font]::new('Microsoft YaHei UI',60,[System.Drawing.FontStyle]::Regular,[System.Drawing.GraphicsUnit]::Pixel)
$keyfont=[System.Drawing.Font]::new('Segoe UI',54,[System.Drawing.FontStyle]::Bold,[System.Drawing.GraphicsUnit]::Pixel)
$fmt=[System.Drawing.StringFormat]::new()
$fmt.Alignment='Center'
$fmt.LineAlignment='Center'
function New-Ink([string]$rgb,[int]$alpha=255) {
 return [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb($alpha,[System.Drawing.ColorTranslator]::FromHtml($rgb)))
}
function Paint-Panel($ink,$x,$y,$width,$height,$rad) {
 $path=[System.Drawing.Drawing2D.GraphicsPath]::new()
 $d=2*$rad
 $path.AddArc($x,$y,$d,$d,180,90)
 $path.AddArc(($x+$width-$d),$y,$d,$d,270,90)
 $path.AddArc(($x+$width-$d),($y+$height-$d),$d,$d,0,90)
 $path.AddArc($x,($y+$height-$d),$d,$d,90,90)
 $path.CloseFigure()
 $g.FillPath($ink,$path)
 $path.Dispose()
}
$paper=New-Ink '#FCFBF6'
$accent=New-Ink '#FFE1A4'
$charcoal=New-Ink '#161D25' 232
$shadow=New-Ink '#050B12' 55
$line=New-Ink '#C9D7E8' 65
$hint=New-Ink '#B8C5CF'
$labels=@('晴天','夕阳','夜景','飘雪')
for($row=0;$row -lt 4;$row++){
 $y=256*$row
 Paint-Panel $shadow 14 ($y+35) 2020 195 52
 Paint-Panel $charcoal 14 ($y+25) 2020 195 52
 for($col=0;$col -lt 5;$col++){
  $x=65+391*$col
  $active=$row -eq $col
  $key=if($col -eq 4){'H'}else{[string]($col+1)}
  $ink=if($active){$accent}elseif($col -eq 4){$hint}else{$paper}
  $badge=if($active){$accent}else{$line}
  $digit=if($active){$charcoal}else{$paper}
  $label=if($col -eq 4){'提示'}else{$labels[$col]}
  if($col -eq 4){$g.FillRectangle($line,($x-36),($y+73),3,101)}
  Paint-Panel $badge ($x+22) ($y+71) 105 105 21
  $g.DrawString($key,$keyfont,$digit,[System.Drawing.RectangleF]::new(($x+22),($y+67),105,105),$fmt)
  $g.DrawString($label,$font,$ink,[System.Drawing.RectangleF]::new(($x+126),($y+55),207,130),$fmt)
 }
}
$modeFont=[System.Drawing.Font]::new('Microsoft YaHei UI',50,[System.Drawing.FontStyle]::Bold,[System.Drawing.GraphicsUnit]::Pixel)
$descFont=[System.Drawing.Font]::new('Microsoft YaHei UI',49,[System.Drawing.FontStyle]::Regular,[System.Drawing.GraphicsUnit]::Pixel)
$nav=@('步行','自由飞行','定程航行','航行暂停')
$tips=@('WASD 移动    F 自由飞行    空格 定程航行    G 喷泉','WASD 移动    Q/E 升降    Shift 加速    F 步行','空格 暂停    ←/→ 逐秒    F 接管    R 步行','空格 继续    T 重播    F 接管    R 步行')
for($row=0;$row -lt 4;$row++){
 $y=1024+256*$row
 Paint-Panel $shadow 14 ($y+35) 2020 195 52
 Paint-Panel $charcoal 14 ($y+25) 2020 195 52
 $g.DrawString($nav[$row],$modeFont,$accent,[System.Drawing.RectangleF]::new(32,($y+49),351,141),$fmt)
 $g.FillRectangle($line,383,($y+73),3,101)
 $g.DrawString($tips[$row],$descFont,$paper,[System.Drawing.RectangleF]::new(394,($y+49),1612,141),$fmt)
}
$img.Save((Join-Path $PSScriptRoot 'Source\CampusGuide.png'),[System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$img.Dispose()
