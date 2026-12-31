$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s125-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1230)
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
function Format-Rate([double]$x){return ($x*100).ToString('0.0',$ru)+' %'}
try{
    $g.Clear([Drawing.Color]::White)
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S125                                 СИНТЕТИЧЕСКИЕ ДАННЫЕ     •     31.12.2026' 57 31 21 $low 1
    Write-PlotText 'Чем слабее согласованный отклик, тем чаще ошибки' 54 73 45 $ink 1
    Write-PlotText 'Сила отклика — минимальное удаление от нуля среди шести измерений проекции H2. Пропуски исключены.' 59 152 24 $grey
    Write-PlotText '1  /  Ошибки в определении знака задержки' 59 225 30 $ink 1
    Write-PlotText 'Группа по силе отклика' 60 292 22 $grey 1
    Write-PlotText 'Независимые знаки  ·  I' 376 292 23 $low 1
    Write-PlotText 'Связанные знаки  ·  G и S' 974 292 23 $purple 1
    $bins=Get-DataTable 'bins'
    $labels=@('1   Самые слабые','2','3','4   Самые сильные')
    for($i=0;$i -lt 4;$i++){
        $y=361+68*$i
        $g.DrawLine($grid,60,($y-13),1515,($y-13))
        Write-PlotText $labels[$i] 61 $y 24 $ink 1
        foreach($panel in @('I','GS')){
            $v=@($bins | Where-Object {$_.rule -eq 'H' -and $_.panel -eq $panel -and [int]$_.cell -eq $i})
            $wrong=[int]$v[0].wrong+[int]$v[1].wrong
            $total=[int]$v[0].answers+[int]$v[1].answers
            $p=$wrong/[double]$total
            $x=if($panel -eq 'I'){380}else{978}
            $br=if($panel -eq 'I'){$low}else{$purple}
            $g.FillRectangle($faint,$x,$y,265,34)
            $g.FillRectangle($br,$x,$y,(1060.0*$p),34)
            Write-Cell (Format-Rate $p) ($x+330) $y 24 $br 1
            Write-Cell ($wrong.ToString()+' / '+$total) ($x+465) $y 22 $grey
        }
    }
    Write-PlotText 'Шкала полос от 0 до 25%. Справа указаны ошибки и число ответов. Обе проверочные половины объединены.' 59 630 21 $grey
    $g.FillRectangle($faint,44,696,1492,405)
    Write-PlotText '2  /  Улучшение прогноза ошибок относительно постоянной частоты' 67 715 30 $ink 1
    Write-PlotText 'Нужно снизить среднюю квадратичную ошибку прогноза хотя бы на 5% и выиграть не менее 10 из 12 серий.' 69 764 23 $grey
    Write-PlotText 'Проверочные серии' 75 826 21 $grey 1
    Write-PlotText 'Данные' 391 826 21 $grey 1
    Write-PlotText 'Снижение ошибки' 598 826 21 $grey 1
    Write-Cell 'Выиграно серий' 1195 826 21 $grey 1
    Write-Cell 'Оба условия' 1417 826 21 $grey 1
    $j=0
    foreach($r in (Get-DataTable 'contrasts' | Where-Object {$_.contrast -eq 'HK'})){
        $y=875+$j*50
        $name=if($r.split -eq '0'){'13–24'}else{'1–12'}
        $panel=if($r.panel -eq 'GS'){'G и S'}else{'I'}
        $skill=[double]$r.skill
        $br=if($skill -ge 0.05){$low}else{$slate}
        $wins=if([int]$r.wins -ge 10){$low}else{$slate}
        $msg=if($r.passed -eq '1'){'Да'}else{'Нет'}
        Write-PlotText $name 77 $y 23 $ink
        Write-PlotText $panel 392 $y 23 $ink
        $g.FillRectangle($blue,603,($y+4),320,21)
        $g.FillRectangle($br,603,($y+4),(4000*$skill),21)
        $g.DrawLine($strong,803,($y-2),803,($y+31))
        Write-Cell (Format-Rate $skill) 999 $y 22 $br 1
        Write-Cell ($r.wins+' / 12') 1195 $y 22 $wins 1
        Write-Cell $msg 1417 $y 22 $high 1
        $j++
    }
    Write-PlotText 'Ни одна из четырёх проверок не выполнила оба условия. Одной силы отклика для надёжного прогноза мало.' 58 1145 24 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's125-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
