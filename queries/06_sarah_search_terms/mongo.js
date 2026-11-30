const cutoff = new Date();
cutoff.setDate(cutoff.getDate() - 30);

db.user_events.aggregate([
    // only Sarah, L30D
    {$match : {user_id: 101, event_type:'search', timestamp: {$gte: cutoff}}},

    // extract the hour from timestamp
    {$set: {hour: {$hour: "$timestamp"}}},

    // convert hour to period of the day
    {$set:{
        period: {
            $switch: {
                branches: [
                    {case: {$lt: ["$hour", 6]}, then: "night"},
                    {case: {$lt: ["$hour", 12]}, then: "morning"},
                    {case: {$lt: ["$hour", 18]}, then: "afternoon"}
                ],
                default: 'evening'
            }
        }
    }},

    // count each period
    {$group: {_id: {term:"$search_term", period: "$period"}, count: {$sum:1}}},
    {$sort: {count:-1, "_id.period" : 1}},

    // group periods while summing counts
    {$group: {
        _id : "$_id.term",
        total: {$sum: "$count"},
        by_period: {$push:{period:"$_id.period",count:"$count"}}
    }},

    // more frequent first, ties solved by alphabetical order
    {$sort: {total: -1, _id:1}},
    {$project: {_id:0,search_term:"$_id", total:1, by_period:1}}
]);