$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s141-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1600,1360)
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
$white=New-PlotBrush '#FFFFFF'
$neutral=New-PlotBrush '#94A8B7'
function Format-Ms([double]$v){return $v.ToString('0.000',$ru)}
function Get-Label([double]$v){return $v.ToString('0.00',$ru)}
function New-Marker([int]$x,[int]$y,$brush,[string]$label){
    $g.FillEllipse($brush,$x-9,$y-9,18,18)
    Write-PlotText $label ($x+15) ($y-16) 22 $brush 1
}
try{
    $g.Clear([Drawing.Color]::White)
    $data=@(Get-DataTable 'summary' | Where-Object { $_.method -eq 'H' -and $_.anchor -ne 'A' })
    $h=@($data | Where-Object { $_.domain -eq 'ms' })
    $v=@($data | Where-Object { $_.domain -eq 'vector' })
    if($h.Count -ne 8 -or $v.Count -ne 8){ throw 'rows' }
    Write-PlotText 'ПЕЛЕНГ    /    S141      •      WhAM, hook 9      /      синтетические записи' 52 32 24 $low 1
    Write-PlotText 'Как кадры и их веса меняют оценку задержки' 49 81 52 $ink 1
    Write-PlotText 'Один сигнал сдвинут в окне на 30 мс. В каждом сравнении момент измерения одинаков для обоих окон.' 54 163 26 $grey
    $g.FillRectangle($blue,54,228,1492,103)
    $g.FillEllipse($low,81,271,18,18)
    Write-PlotText 'Векторы WhAM' 114 260 26 $low 1
    $g.FillEllipse($purple,380,271,18,18)
    Write-PlotText 'Прогноз в миллисекундах' 414 260 26 $purple 1
    $g.DrawLine($goal,896,279,969,279)
    Write-PlotText 'Заранее заданный порог' 989 260 26 $high 1
    Write-PlotText 'Метка' 52 385 23 $ink 1
    Write-PlotText 'Вклад кадров / вклад весов' 298 364 28 $ink 1
    Write-PlotText 'Взаимная компенсация' 1010 364 28 $ink 1
    Write-PlotText 'Группа и окно' 53 426 21 $grey
    Write-PlotText 'Отношение среднеквадратичных величин' 299 410 21 $grey
    Write-PlotText 'Доля суммы квадратов, %' 1011 410 21 $grey
    for($i=0;$i -lt 8;$i++){
        $y=531+65*$i
        if(($i % 4) -le 1){$g.FillRectangle($faint,54,$y-32,1492,64)}
        $panel=if($h[$i].panel -eq 'B'){'Баланс'}else{'Равномерно'}
        $anchor=if($h[$i].anchor -eq '0'){'0'}else{'30'}
        Write-PlotText $panel 63 ($y-14) 20 $ink
        Write-Cell $h[$i].source 217 ($y-14) 20 $ink 1
        Write-Cell $anchor 265 ($y-14) 20 $ink
    }
    for($i=0;$i -le 3;$i++){
        $x=330+174*$i
        if($i -eq 2){$pen=$goal;$brush=$high}else{$pen=$base;$brush=$grey}
        $g.DrawLine($pen,$x,497,$x,1021)
        Write-Cell ("$i"+'×') $x 453 22 $brush 1
    }
    for($i=0;$i -le 5;$i++){
        $x=1038+90*$i
        if($i -eq 5){$pen=$goal;$brush=$high}else{$pen=$base;$brush=$grey}
        $g.DrawLine($pen,$x,497,$x,1021)
        Write-Cell ([string]($i*10)) $x 453 22 $brush 1
    }
    for($i=0;$i -lt 8;$i++){
        $y=531+65*$i
        $r=[double]$v[$i].values/[double]$v[$i].weights
        $t=[double]$h[$i].values/[double]$h[$i].weights
        $a=[int](330+174*$r)
        $b=[int](330+174*$t)
        $u=[int](1038+900*[double]$v[$i].K)
        $w=[int](1038+900*[double]$h[$i].K)
        $g.DrawLine($base,$b,$y,$a,$y)
        $g.DrawLine($base,$u,$y,$w,$y)
        New-Marker $b $y $purple (Get-Label $t)
        New-Marker $a $y $low (Get-Label $r)
        New-Marker $u $y $low ((100*[double]$v[$i].K).ToString('0.0',$ru))
        $g.FillEllipse($purple,$w-9,$y-9,18,18)
        Write-PlotText ((100*[double]$h[$i].K).ToString('0.0',$ru)) ($w-73) ($y-16) 22 $purple 1
    }
    Write-PlotText 'A и F — два воспроизведения одной серии. 0 и 30 — сдвиг окна в мс, из которого взята общая метка.' 53 1048 22 $grey
    Write-PlotText 'В каждой строке 720 импульсов. Строки зависимы. Положительная компенсация означает, что эффекты частично гасят друг друга.' 53 1091 21 $grey
    $g.FillRectangle($green,54,1166,1492,150)
    Write-PlotText 'В векторах вклад кадров выше в 2,72–2,88 раза. В прогнозе — в 1,23–1,44 раза.' 79 1192 29 $ink 1
    Write-PlotText 'После выравнивания по времени среднеквадратичная разница прогнозов составляет 1,44–1,80 мс.' 81 1250 25 $ink
    $bmp.Save((Join-Path $PSScriptRoot 's141-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($white,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$neutral)+@($fonts.Values)){$v.Dispose()}
}
