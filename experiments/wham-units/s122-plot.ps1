$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s122-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1210)
$g=[System.Drawing.Graphics]::FromImage($bmp)
$g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$g.SmoothingMode=[Drawing.Drawing2D.SmoothingMode]::AntiAlias
function New-PlotBrush([string]$color){return [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($color))}
$ink=New-PlotBrush '#152E46'
$grey=New-PlotBrush '#4D6576'
$low=New-PlotBrush '#006F79'
$high=New-PlotBrush '#C74419'
$faint=New-PlotBrush '#EFF4F7'
$grid=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#D7E0E7'),1)
$base=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#BACDD7'),1)
$fonts=@{}
function Write-PlotText([string]$label, [int]$x, [int]$y,[int]$size,$brush,[int]$bold=0){
    $key="$size-$bold"
    if(-not $fonts.ContainsKey($key)){ $fonts[$key]=[Drawing.Font]::new('Segoe UI',$size,[Drawing.FontStyle]$bold,[Drawing.GraphicsUnit]::Pixel) }
    $g.DrawString($label,$fonts[$key],$brush,[float]$x,[float]$y)
}
$blue=New-PlotBrush '#DDECF2'
$green=New-PlotBrush '#D7F0EC'
$orange=New-PlotBrush '#FBE7DE'
$soft=New-PlotBrush '#EFE9F7'
$strong=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#30536A'),3)
$weak=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#93A6B4'),2)
$weak.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash

function Write-Cell([string]$label,[int]$x,[int]$y,[int]$size,$brush,[int]$bold=0){
    $key="$size-$bold"
    if(-not $fonts.ContainsKey($key)){ $fonts[$key]=[Drawing.Font]::new('Segoe UI',$size,[Drawing.FontStyle]$bold,[Drawing.GraphicsUnit]::Pixel) }
    $w=$g.MeasureString($label,$fonts[$key]).Width
    Write-PlotText $label ($x-[int]($w/2)) $y $size $brush $bold
}


$slate=New-PlotBrush '#42627B'
$purple=New-PlotBrush '#775292'
$goal=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#B33E1E'),3)
$goal.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash
$halo=[Drawing.Pen]::new([Drawing.Color]::White,2)
$point=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(40,0,111,121))
$line=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#C9471A'),4)
$under=[Drawing.Pen]::new([Drawing.Color]::White,7)
$line.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash
$under.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash
$line.DashPattern=[single[]]@(3.5,2.5)
$under.DashPattern=[single[]]@(2,1.428571)
try{
    $g.Clear([Drawing.Color]::White)
    $data=Get-DataTable 'skills'
    $signs=Get-DataTable 'signs'|Where-Object {$_.arm -eq 'all'}
    $bytes=[IO.File]::ReadAllBytes((Join-Path $PSScriptRoot 's122-points.bin'))
    if($bytes.Length -ne 115200){throw 'Expected 5760 pairs'}
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    •    S122    /    СИНТЕТИЧЕСКИЕ ДАННЫЕ' 59 31 22 $low 1
    Write-PlotText 'Две проекции WhAM отражают модуль и знак задержки' 57 75 46 $ink 1
    Write-PlotText '5 760 событий при двух положениях окна. Пунктир показывает точную величину для каждой задачи.' 60 145 25 $grey
    for($j=0;$j -lt 2;$j++){
        $x=114+752*$j
        $top=292
        $bottom=672
        $name=@('H1','H2')[$j]
        $target=@('folded','signed')[$j]
        $row=$data|Where-Object {$_.arm -eq $name -and $_.target -eq $target}
        $factor=@(2.5,5.0)[$j]
        $title=@('H1   ·   Модуль задержки','H2   ·   Задержка со знаком')[$j]
        Write-PlotText $title ($x-4) 204 31 $ink 1
        Write-PlotText 'Оценка по проекции, мс' ($x-4) 249 21 $grey
        $lower=@(0,-5)[$j]
        $ys=@(76,38)[$j]
        for($k=$lower;$k -le 5;$k++){
            $yp=$bottom-($k-$lower)*$ys
            $pen=if($k -eq 0){$weak}else{$grid}
            $g.DrawLine($pen,$x,$yp,($x+620),$yp)
            Write-Cell ([string]$k) ($x-27) ($yp-14) 21 $grey
        }
        for($k=-5;$k -le 5;$k++){
            $xp=$x+310+62*$k
            $pen=if($k -eq 0){$weak}else{$grid}
            $g.DrawLine($pen,$xp,$top,$xp,$bottom)
            Write-Cell ([string]$k) $xp ($bottom+8) 21 $grey
        }
        for($i=0;$i -lt 5760;$i++){
            $dx=[BitConverter]::ToSingle($bytes,20*$i)
            for($m=0;$m -lt 2;$m++){
                $dy=[BitConverter]::ToSingle($bytes,(20*$i+4+8*$j+4*$m))
                $g.FillEllipse($point,[float]($x+310+62*$dx-2.2),[float]($bottom-$ys*($dy-$lower)-2.2),[float]4.4,[float]4.4)
            }
        }
        foreach($pen in @($under,$line)){
            if($j -eq 0){
                $g.DrawLine($pen,$x,$top,($x+310),$bottom)
                $g.DrawLine($pen,($x+310),$bottom,($x+620),$top)
            }else{
                $g.DrawLine($pen,$x,$bottom,($x+620),$top)
            }
        }
        Write-Cell 'Истинная задержка со знаком, мс' ($x+310) 721 23 $ink
        $v0=([double]$row.mae0*$factor).ToString('0.000',$ru)
        $v1=([double]$row.mae30*$factor).ToString('0.000',$ru)
        Write-Cell ('Средняя абсолютная ошибка   '+$v0+' и '+$v1+' мс') ($x+310) 774 23 $low 1
    }
    $g.DrawLine($base,60,831,1511,831)
    Write-PlotText 'Как часто верно определён знак?' 59 864 33 $ink 1
    Write-PlotText 'Отдельная проверка на 1 440 событиях с независимыми задержками. Ответ принят только при согласии' 60 919 23 $grey
    Write-PlotText 'трёх вариантов H2 в обеих нарезках.' 60 952 23 $grey
    $right=[int]$signs.forward
    $miss=[int]$signs.reverse
    $rest=1440-$right-$miss
    $g.FillRectangle($low,65,1019,$right,30)
    $g.FillRectangle($high,(65+$right),1019,$miss,30)
    $g.FillRectangle($blue,(65+$right+$miss),1019,$rest,30)
    Write-PlotText ("$right верных") 61 1068 25 $low 1
    Write-PlotText ("$miss ошибок") 412 1068 25 $high 1
    Write-PlotText ("$rest без ответа") 735 1068 25 $slate 1
    $pct=([double]$signs.accuracy*100).ToString('0.0',$ru)
    Write-PlotText ($pct+'% верных среди принятых ответов. Наличие дискретных единиц эта проверка не устанавливает.') 60 1130 24 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's122-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($point,$line,$under,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
