# Basic Client, Field and Farm, Tank Mix Info

This can be used to pull all primary data required for any app. Infor is down to field level and includes:

* Client/account info
* Farm info
  + Farm name
  + Latitude & longitude
  + Farm Altitude
  + Time Zone
* Field info by farm
  + Latitude & longitude
  + Field Area (most recent season)
  + Field Border in GeoJson Polygon format
* Fertilizer Tank Mixes By field
  + Tank

API: <https://agriwizapi20200608045939.azurewebsites.net/api/FarmFieldInfo?apiPassword=........>

![](data:image/png;base64...)

<https://agriwizapi20200608045939.azurewebsites.net/api/FertRecPerFieldPerHaPerWeek?&apiPassword=...............>

# Fertilizer and Element Recommendation

This CSV table summarises fertilizer and element recommendations based on an irrigation schedule using historic climate data at a weekly resolution. This data includes:

* Farm data
  + Farm Name
  + Farm ID
* Field data
  + Field Name
  + Field ID
* Season data
  + Season Name
  + Season ID
  + Date season Week Starts (local date time)
  + Field Area for that week
  + Fertilizer name (column header). If fertilizer has a “T” prefix it is a tank applied fertilizer. If not, it is applied via field or folia application methods. The quantity of fertilizer is given in kg/field/week. Note the number of columns and header titles will change depending on the fertilizers used for the period.
  + Elemental recommendations are given in:
    - Total application recommendation element quantity per total field per week (e.g. N\_KgPerField).
    - Total field recommendation applied via non-enriched irrigation water application methods (e.g. NonTank\_N\_KgPerFld).
    - Total field recommendation applied via enriched irrigation water application methods (e.g. Tank\_N\_KgPerFld).
  + Expected irrigation EC as a result of the added fertilizer to the irrigation water. This is in µS/cm, and excludes the EC contribution from the unenriched irrigation water.

![](data:image/png;base64...)

# Climate Forecast/History

## By Hour

Forecast data by hour by farm in local and UTC time.

<https://agriwizapi20200608045939.azurewebsites.net/api/WeatherForcastByHrByUser?apiPassword>..........

![](data:image/png;base64...)

## By Day

Weather forecast/history summarised by day

https://agriwizapi20200608045939.azurewebsites.net/api/ClimateByDayForFarm?ApiPassword=........

![A white sheet with many small squares  Description automatically generated with medium confidence](data:image/png;base64...)

# Fertilizer Tank Detail

<https://agriwizapi20200608045939.azurewebsites.net/api/UserDetail>......

https://agriwizapi20200608045939.azurewebsites.net/api/TankMixSelection?apiPassword.......

![](data:image/png;base64...)

# Irrigation Schedule vs Controller Logs

Compares on a daily resolution the quantity of water recommended using the short-term weather forecast vs the logged irrigation schedule received from the controller. If there is no controller logs then the log columns will not be present. Note this requires that the user calls irrigation schedule forecasts at least every 14 days. VolPlant is the quantity of water placed in the root zone. VolTot is total water applied (in and out of root zone). The prefix Schedule indicates values scheduled by Agriwiz. The log prefix indicates data derived from the controller logs. IrrigFlowRate\_M3ZFieldZHr is the calculated irrigation flow rate in cubic meters per field per hour calculated from the irrigation specs in Agriwiz.

![](data:image/png;base64...)

Element, Fertilizer, Irrigation Recommendation and quantity of element and fertilizer applied per cubic meter of irrigation water per irrigation period

This API combines AgriWiz logged irrigation recommendations with logged fertilizer tank compositions to provide a detailed estimate of the quantity of fertilizer applied to a field based on the quantity of water recommended. It is recommended that relatively small timeframes are used in the date filters to prevent API timeouts. Note this is only the nutrition supplied via the irrigation water. If the user knows how much water they actually applied and the tank mix recipes where followed the user can work out the actual amount of fertilizer the user gave to a field, both in terms of element and fertilizer quantity.

https://agriwizapi20200608045939.azurewebsites.net/api/NutrientsByFertigationRec?apiPassword=.........

Data presented includes:

* Farm Name
* Fertilizer Mix Name
* Field Name
* Irrigation Start and End Time (in UTC)
* Field Area at time of irrigation
* Irrigation Volume recommended in cubic meters per ha
* Irrigation Volume Placed in the Root Zone in cubic meters per ha (IrrigVolPlant\_M3Zha)
* Irrigation Volume recommended in cubic meters for the field
* Irrigation Volume Placed in the Root Zone in cubic meters for the field(IrrigVolPlant\_M3ZField)
* Quantity of element supplied per cubic meter of enriched irrigation water (El\_N\_kgZm3, El\_P\_kgZm3, El\_K\_kgZm3 …..)
* Quantity of fertilizer that would be applied to the field in the root zone if the correct quantity of water was applied to the field (El\_N\_Plt\_kgZHa, El\_P\_Plt\_kgZHa, El\_K\_Plt\_kgZHa…..)
* Quantity of fertilizer that would be applied to the field if the correct quantity of water was applied to the field (El\_N\_Total\_kgZHa, El\_P\_Total\_kgZHa, El\_K\_Total\_kgZHa…..)
* The quantity of fertilizer (kg) applied per cubic meter of irrigation water applied during the specified irrigation period (e.g. AS (21%)\_kgZm3). Note the number and names of column headers will change depending on the fertilizers used.

![](data:image/png;base64...)

# Field Monitoring App

These are the data fields that would need to be returned in a csv file to us for field monitoring:

FarmID int NULL,

FieldID int NULL,

DateRecorded smalldatetime NULL, Date & time (Local) that reading was taken

DateLastRecord smalldatetime NULL, Date & time that monitoring period started from

IrrigationRawRecd\_1\_ml decimal(8, 1) NULL, Qty of water (ml) collected in drum for station 1

IrrigationRawRecd\_2\_ml decimal(8, 1) NULL,

IrrigationRawRecd\_3\_ml decimal(8, 1) NULL,

EcUnEnriched\_uS smallint NULL, Unenriched irrigation water EC (µS/cm)

EcRecd\_1\_uS smallint NULL, EC (µS/cm) of water in drum from station 1

EcRecd\_2\_uS smallint NULL,

EcRecd\_3\_uS smallint NULL,

EcRecd\_4\_uS smallint NULL,

PhUnenriched decimal(5, 3) NULL, pH of unenriched irrigation water

PhRecd\_1 decimal(5, 3) NULL, pH of water in drum at station 1

PhRecd\_2 decimal(5, 3) NULL,

PhRecd\_3 decimal(5, 3) NULL,

PhRecd\_4 decimal(5, 3) NULL,

EcSoilWaterRecd\_1\_uS smallint NULL, EC (µS/cm) of water in soil extraction tube for st. 1

EcSoilWaterRecd\_2\_uS smallint NULL,

EcSoilWaterRecd\_3\_uS smallint NULL,

EcSoilWaterRecd\_4\_uS smallint NULL,

PhSoilWaterRecd\_1 decimal(5, 3) NULL, pH of water in soil extraction tube for st. 1

PhSoilWaterRecd\_2 decimal(5, 3) NULL,

PhSoilWaterRecd\_3 decimal(5, 3) NULL,

PhSoilWaterRecd\_4 decimal(5, 3) NULL,

Rain\_mm int NULL, Rain (mm) for monitoring period

WaterPot\_1\_kPa decimal(5, 1) NULL, Soil water potential (kPa) for station 1

WaterPot\_2\_kPa decimal(5, 1) NULL,

WaterPot\_3\_kPa decimal(5, 1) NULL,

WaterPot\_4\_kPa decimal(5, 1) NULL,

TempSoil\_1\_C decimal(3, 1) NULL, Soil temperature for station 1

TempSoil\_2\_C decimal(3, 1) NULL,

TempSoil\_3\_C decimal(3, 1) NULL,

TempSoil\_4\_C decimal(3, 1) NULL,

UserName nvarchar(256) NULL AgriWiz user name

I would probably not bother with the soil water potential and temperature as most users now use fully automated probes for this.

The place where there is the greatest room for confusion is the DateRecorded and DateLastRecorded. The date recorded is the current date and the app can probably load the current date and time when the record was entered into the app. The DateLast recorded, is when the user started the monitoring period i.e. emptied or installed the monitoring drum. In our application we will pre-populate this field with the last DateRecorded value for this field. This may however not be correct as some weeks may have been missed regarding monitoring. If the date and time is incorrect for this value will significantly over or underestimate the variances between recommended and actual and the quantity of water given. If it is the first record that is entered for a field the time of setting up the monitoring station and placing a monitoring tube into the sample drum must be entered.

EcUnEnriched\_uS, PhUnenriched, Rain\_mm, are auto populated with the values of the last field record on the same farm where non-Null values were entered in these data fields within the past 5 hours. You could probably work this logic into your app.

Compulsory data fields are:

* FarmID
* FieldID
* DateRecorded
* DateLastRecord
* IrrigationRawRecd\_1\_ml

If a value is missing, then a null value must be loaded not a 0. If there is no irrigation load a value of 0.1.
