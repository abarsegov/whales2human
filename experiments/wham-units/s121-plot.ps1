$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s121-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1140)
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
$point=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(56,0,111,121))
$line=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#C9471A'),4)
$under=[Drawing.Pen]::new([Drawing.Color]::White,7)
$line.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash
$under.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash
$line.DashPattern=[single[]]@(3.5,2.5)
$under.DashPattern=[single[]]@(2,1.428571)
try{
    $g.Clear([Drawing.Color]::White)
    $data=Get-DataTable 'skills'
    $row=$data|Where-Object {$_.arm -eq 'H' -and $_.mode -eq 'G' -and $_.target -eq 'folded'}
    $bytes=[IO.File]::ReadAllBytes((Join-Path $PSScriptRoot 's121-points.bin'))
    if($bytes.Length -ne 69120){throw 'Expected 5760 events'}
    Write-PlotText 'ПЕЛЕНГ     /     WhAM     •     S121     /     СИНТЕТИЧЕСКИЕ ДАННЫЕ' 63 34 22 $low 1
    Write-PlotText 'Проекция WhAM отражает модуль задержки' 58 80 48 $ink 1
    Write-PlotText 'Одна шкала, построенная на отдельной выборке, применена к 5 760 событиям при двух положениях окна.' 62 153 25 $grey
    Write-PlotText 'Каждая точка — одно событие. Пунктир показывает идеальную оценку модуля задержки.' 62 190 25 $grey
    for($j=0;$j -lt 2;$j++){
        $x=114+752*$j
        $top=352
        $bottom=732
        $ms=@(0,30)[$j]
        $score=[double]$row.("skill"+$ms)
        $mae=2.5*[double]$row.("mae"+$ms)
        Write-PlotText ("Положение окна    "+$ms+" мс") ($x-5) 261 31 $ink 1
        Write-PlotText 'Оценка модуля задержки по WhAM, мс' ($x-4) 306 21 $grey
        for($k=0;$k -le 5;$k++){
            $yp=$bottom-76*$k
            $g.DrawLine($grid,$x,$yp,($x+620),$yp)
            Write-Cell ([string]$k) ($x-27) ($yp-14) 21 $grey
        }
        for($k=-5;$k -le 5;$k++){
            $xp=$x+310+62*$k
            $pen=if($k -eq 0){$weak}else{$grid}
            $g.DrawLine($pen,$xp,$top,$xp,$bottom)
            Write-Cell ([string]$k) $xp ($bottom+10) 21 $grey
        }
        for($i=0;$i -lt 5760;$i++){
            $dx=[BitConverter]::ToSingle($bytes,12*$i)
            $dy=[BitConverter]::ToSingle($bytes,(12*$i+4+4*$j))
            $g.FillEllipse($point,[float]($x+310+62*$dx-2.35),[float]($bottom-76*$dy-2.35),[float]4.7,[float]4.7)
        }
        foreach($pen in @($under,$line)){
            $g.DrawLine($pen,$x,$top,($x+310),$bottom)
            $g.DrawLine($pen,($x+310),$bottom,($x+620),$top)
        }
        Write-Cell 'Заданная задержка со знаком, мс' ($x+310) 784 23 $ink
        $g.FillRectangle($green,($x-22),846,664,91)
        Write-PlotText ('Средняя абсолютная ошибка   '+$mae.ToString('0.000',$ru)+' мс') ($x-7) 855 26 $low 1
        Write-PlotText ('Снижение квадратичной ошибки   '+(100*$score).ToString('0.0',$ru)+'%') ($x-7) 897 21 $ink
    }
    Write-PlotText 'Для сравнения использована постоянная оценка 2,5 мс. В каждом из 24 повторов WhAM точнее.' 64 978 25 $ink 1
    Write-PlotText 'Одинаковая оценка может соответствовать двум разным знакам. Этот результат сам по себе' 64 1031 24 $grey
    Write-PlotText 'не позволяет различить дискретные единицы и непрерывную структуру.' 64 1067 24 $grey
    $bmp.Save((Join-Path $PSScriptRoot 's121-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($point,$line,$under,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
