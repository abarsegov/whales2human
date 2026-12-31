$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s140-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1600,1390)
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
try{
    $g.Clear([Drawing.Color]::White)
    $table=@(Get-DataTable 'summary' | Where-Object { $_.method -eq 'H' -and $_.domain -eq 'ms' })
    $gaps=@(Get-DataTable 'gaps' | Where-Object { $_.method -eq 'H' })
    $sets=@('I','I','B','B')
    $sounds=@('A','F','A','F')
    $labels=@('Равномерные, A','Равномерные, F','С балансом, A','С балансом, F')
    if($table.Count -ne 4 -or $gaps.Count -ne 4){throw 'Missing rows'}
    Write-PlotText 'ПЕЛЕНГ    /    S140     •     СИНТЕТИЧЕСКИЕ СИГНАЛЫ     /     12 ОТЛОЖЕННЫХ СЕРИЙ' 53 35 21 $low 1
    Write-PlotText 'Общая метка времени не устранила расхождение' 49 82 48 $ink 1
    Write-PlotText 'Один и тот же сигнал сдвинули в окне на 30 мс. В каждом положении измерили векторы в обеих точках,' 54 160 25 $grey
    Write-PlotText 'найденных детектором. Так можно по отдельности изменить положение сигнала и время измерения.' 54 199 25 $grey
    Write-PlotText 'Изменение прогноза задержки, мс' 52 279 31 $ink 1
    $g.FillRectangle($low,761,289,26,20)
    Write-PlotText 'Положение в окне' 798 282 23 $ink
    $g.FillRectangle($purple,1127,289,26,20)
    Write-PlotText 'Время измерения' 1163 282 23 $ink
    $x0=418
    $w=946
    $highest=($table | ForEach-Object {[Math]::Max([double]$_.grid,[double]$_.peak)} | Measure-Object -Maximum).Maximum
    $max=[Math]::Ceiling($highest*2)/2
    foreach($i in 0..4){
        $xx=$x0+($w*$i/4)
        $g.DrawLine($grid,[float]$xx,375,[float]$xx,758)
        Write-Cell (($max*$i/4).ToString('0.###',$ru)) $xx 337 21 $grey
    }
    for($i=0;$i -lt 4;$i++){
        $p=$sets[$i]
        $s=$sounds[$i]
        $row=$table | Where-Object { $_.panel -eq $p -and $_.source -eq $s }
        $y=389+95*$i
        Write-PlotText $labels[$i] 54 ($y+15) 25 $ink 1
        $g.FillRectangle($low,$x0,$y,[int]($w*[double]$row.grid/$max),25)
        $g.FillRectangle($purple,$x0,($y+34),[int]($w*[double]$row.peak/$max),25)
        Write-Cell (Format-Ms $row.grid) 1467 ($y-5) 24 $low 1
        Write-Cell (Format-Ms $row.peak) 1467 ($y+29) 24 $purple 1
    }
    Write-PlotText 'Показана среднеквадратичная величина каждого вклада по 720 импульсам. Длины столбцов не складываются.' 53 775 22 $grey
    $g.DrawLine($base,53,835,1545,835)
    Write-PlotText 'В скольких случаях прогнозы разошлись минимум на 0,5 мс' 52 864 30 $ink 1
    Write-PlotText 'В каждом ряду сравниваются два положения одной записи. Меняется только выбор меток времени.' 54 918 22 $grey
    $titles=@('Свои метки','Метка 0 мс','Метка 30 мс','Обе метки¹','Акустика²')
    $fields=@('original','fixed0','fixed30','both','midpoint')
    foreach($k in 0..4){Write-Cell $titles[$k] (494+231*$k) 975 21 $grey 1}
    foreach($i in 0..3){
        $p=$sets[$i]
        $s=$sounds[$i]
        $row=$gaps | Where-Object { $_.panel -eq $p -and $_.source -eq $s }
        $y=1024+48*$i
        if($i%2 -eq 0){$g.FillRectangle($faint,52,($y-3),1492,44)}
        Write-PlotText $labels[$i] 54 $y 23 $ink
        foreach($k in 0..4){
            $field=$fields[$k]
            Write-Cell ([string]$row.$field) (494+231*$k) ($y-2) 25 $ink 1
        }
    }
    Write-PlotText '¹ Расхождение осталось при каждом из двух способов зафиксировать время.   ² Оба окна измерены в общей акустической точке.' 54 1232 20 $grey
    Write-PlotText 'A и F — два воспроизведения одних задержек при разных акустических условиях. Веса WhAM заморожены.' 54 1276 21 $grey
    Write-PlotText 'У 1 087 из 1 323 импульсов исходное расхождение сохранилось с тем же знаком при обеих фиксированных метках.' 54 1327 23 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's140-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($white,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$neutral)+@($fonts.Values)){$v.Dispose()}
}
