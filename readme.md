# Touchpoints


## What is the Touchpoints dataset? 
The touchpoints dataset is a collection of customer "Touchpoints/Activities/Events" pulled into a single table. The goal of it is to provide a **high level** overview of the events happening in the business in a single place. 
It does not provide a deep domain specific drilldown, but it does allow end to end reporting. If deep domain specific reporting is required, the interaction links back to its source and allows the source data to carry the burden. 


## Core philosophies

### Events are recorded along with when they happened. As an example: 
An appointment on Monday will show up as a touchpoint that happened on Monday. An appointment that was "set" on Monday by the planner that took place on Wednesday would generate **two** touchpoints: 
One "Set" touchpoint for Monday and a "Presented" touchpoint for Wednesday.

### One stop high level shop
The touchpoints table does not contain much detail about the touchpoints beyond:
- when they happened, 
- what they are
- Who they happened to: Lead and store. 

### Link back to the source touchpoint
All touchpoints aim to carry an "external_id" with them. This ID allows the analyst to pull further domain specific detail about any touchpoint quickly and validate figures. The dataset does
- Appointment related touchpoints will relate back to the appointment table in the external id

### Unopinionated and non-interfering growth.
* Unopinionated * Touchpoints do not have to be limited to the most specific to a specific side of the business. 
* If you want to add review touchpoints, do so, if you want to add a touchpoint for every web click, you are free to do so. 

* Non-interfering with growth* adding more touchpoints to the table should not break existing reporting.

### All encompassing
When touchpoints are added we attempt to add all of that type of touchpoint without filtering it. If, for example, we want to add all appointments set by callers to the touchpoints table. 
We would first add all appointments that happened in the business at all. Then find a way to filter down those touchpoints, we always want to be able to match at the grand total figures. 

## Touchpoints are Customer Engagement Events
Touchpoints represent customer engagement events that are meaningful interactions with the business. These touchpoints need to be carefully curated to avoid saturating your pipeline and spreading revenue attribution too thin. 
Additionally, Touchpoints need to be *significantly* meaningful in terms of customer interactions and interest from the customer. 




## Data Structure
tomato = The World's largest potato







## How to add new touchpoint types

Modify the config.csv
