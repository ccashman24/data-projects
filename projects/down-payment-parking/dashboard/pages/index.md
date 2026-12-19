---
title: Where should your down payment sit?
---

You're saving for a house and will need the money in a few years. This dashboard replays every start month since 1926 to show what would have happened in stocks, T-bills or half of each.

<Slider title="Already saved" name=start min=0 max=100000 step=1000 defaultValue=20000 fmt=usd0 size=full/>
<Slider title="Added each month" name=monthly min=0 max=5000 step=100 defaultValue=1000 fmt=usd0 size=full/>

<ButtonGroup name=years title="Years until you buy">
  <ButtonGroupItem valueLabel="1" value="1"/>
  <ButtonGroupItem valueLabel="2" value="2" default/>
  <ButtonGroupItem valueLabel="3" value="3"/>
  <ButtonGroupItem valueLabel="4" value="4"/>
  <ButtonGroupItem valueLabel="5" value="5"/>
</ButtonGroup>

<ButtonGroup name=era title="Start months to include">
  <ButtonGroupItem valueLabel="Since 1926" value="1926-01-01"/>
  <ButtonGroupItem valueLabel="Since 1960" value="1960-01-01" default/>
</ButtonGroup>

```sql outcomes
select
    strategy, start_month, end_month,
    ${inputs.start} * start_multiple + ${inputs.monthly} * monthly_multiple as final_savings,
    ${inputs.start} + ${inputs.monthly} * 12 * years as put_in
from market.saving_windows
where years = ${inputs.years} and start_month >= '${inputs.era}'::date
order by start_month, strategy
```

```sql summary
with paired as (
    select o.*, t.final_savings as tbill_savings
    from ${outcomes} o
    join ${outcomes} t on t.start_month = o.start_month and t.strategy = 'T-bills'
)
select
    strategy,
    avg(case when final_savings < put_in then 1 else 0 end) as lost_money,
    case when strategy <> 'T-bills' then avg(case when final_savings < tbill_savings then 1 else 0 end) end as behind_tbills,
    min(final_savings) as worst,
    median(final_savings) as typical,
    max(final_savings) as best,
    max(put_in) as put_in,
    case strategy when 'Stocks' then 1 when 'Half and half' then 2 else 3 end as sort_order
from paired
group by strategy
order by sort_order
```

```sql stocks
select * from ${summary} where strategy = 'Stocks'
```

<BigValue data={stocks} value=put_in title="You put in" fmt=usd0/>
<BigValue data={stocks} value=behind_tbills title="Stocks finished behind T-bills" fmt=pct0/>
<BigValue data={stocks} value=lost_money title="Stocks lost money" fmt=pct0/>
<BigValue data={stocks} value=worst title="Worst result in stocks" fmt=usd0/>

<DataTable data={summary} rows=all>
  <Column id=strategy title="Where it sat"/>
  <Column id=lost_money title="Lost money" fmt=pct0/>
  <Column id=behind_tbills title="Behind T-bills" fmt=pct0/>
  <Column id=worst title="Worst" fmt=usd0/>
  <Column id=typical title="Typical (median)" fmt=usd0/>
  <Column id=best title="Best" fmt=usd0/>
</DataTable>

## What you'd have had, by start month

<LineChart
  data={outcomes}
  x=start_month
  y=final_savings
  series=strategy
  yFmt=usd0
  yAxisTitle="Savings at the end"
  xAxisTitle="Month you started saving"
  seriesColors={{'Stocks': '#f47230', 'Half and half': '#00b894', 'T-bills': '#257de0'}}
  seriesOrder={['Stocks', 'Half and half', 'T-bills']}
>
  <ReferenceLine data={stocks} y=put_in label="What you put in" hideValue=true labelPosition=belowStart/>
</LineChart>

## Does waiting longer make stocks safer?

How often each choice ended below what you put in, by years until you buy.

```sql by_years
select
    strategy,
    cast(years as integer) || case when years = 1 then ' year' else ' years' end as time_frame,
    avg(case when ${inputs.start} * start_multiple + ${inputs.monthly} * monthly_multiple
                  < ${inputs.start} + ${inputs.monthly} * 12 * years then 1 else 0 end) as lost_money
from market.saving_windows
where start_month >= '${inputs.era}'::date and strategy <> 'T-bills'
group by strategy, years
order by years, strategy
```

<BarChart
  data={by_years}
  x=time_frame
  y=lost_money
  series=strategy
  type=grouped
  sort=false
  yFmt=pct0
  labels=true
  seriesColors={{'Stocks': '#f47230', 'Half and half': '#00b894'}}
  seriesOrder={['Stocks', 'Half and half']}
/>

## Replay a moment in history

```sql moments
select * from (values
    ('1929-09-01', 'Sep 1929: Great Crash', 1),
    ('1973-01-01', 'Jan 1973: oil crisis', 2),
    ('1982-08-01', 'Aug 1982: long rally', 3),
    ('2000-04-01', 'Apr 2000: dot-com bust', 4),
    ('2007-11-01', 'Nov 2007: financial crisis', 5),
    ('2009-03-01', 'Mar 2009: recovery', 6),
    ('2020-01-01', 'Jan 2020: COVID', 7)
) t(start_month, label, sort_order)
order by sort_order
```

<Dropdown data={moments} name=moment value=start_month label=label order=sort_order title="Start saving in" defaultValue="2007-11-01"/>

```sql replay
select
    strategy,
    ${inputs.start} * start_multiple + ${inputs.monthly} * monthly_multiple as final_savings,
    ${inputs.start} + ${inputs.monthly} * 12 * years as put_in,
    final_savings - put_in as gain
from market.saving_windows
where years = ${inputs.years} and start_month = '${inputs.moment.value}'::date
order by case strategy when 'Stocks' then 1 when 'Half and half' then 2 else 3 end
```

The dashed line is the <Value data={replay} column=put_in fmt=usd0/> you'd have put in.

<BarChart data={replay} x=strategy y=final_savings yFmt=usd0 sort=false colorPalette={['#257de0']}>
  <ReferenceLine data={replay} y=put_in hideValue=true/>
</BarChart>

<DataTable data={replay} rows=all>
  <Column id=strategy title="Where it sat"/>
  <Column id=final_savings title="Ended with" fmt=usd0/>
  <Column id=gain title="Gain or loss" fmt=usd0/>
</DataTable>

## About the numbers

- **Stocks** are the whole US stock market with dividends. **T-bills** are one-month Treasury bills. **Half and half** is rebalanced every month.
- Monthly savings go in at the end of each month. Taxes, fees and inflation are left out.
- Start months overlap, so nearby results share most of the same returns. Treat the percentages as history, not odds.
- This shows what happened in the past. It isn't financial advice.

Source: Kenneth R. French Data Library, Fama/French factors, through October 2026.
