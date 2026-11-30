const cut = new Date();            
cut.setMonth(cut.getMonth() - 6); 
cut;                                

db.user_events.find({
    user_id:101, event_type:'product_view', timestamp:{$gte : cut}}).sort({timestamp:-1}).limit(5)