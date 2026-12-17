# Day 3: late delivery model

**Done**
- Built features known at order time, with a time-based train/validation/test split
- Compared logistic regression and random forest; chose logistic regression on validation data

**Test results**
- PR-AUC 0.076 (random guessing 0.035)
- Recall 43%, precision 6.3%, 23.9% of orders flagged

**Limit**
- Not accurate enough for automatic action. The late rate fell from 9.9% (validation) to 3.5% (test)

**Next**
- Power BI dashboard
