**Market basket analysis**


*The business problem*

The restaurant has transaction data containing customer purchasing behavior. But identifying the relationship between the products by guessing, or manually can be difficult and inaccurate, especially with the large number of items.


*The proposed solution*
The project applies the Market basket analysis using the apriori algorithm and the association rule to identify associations between menu items.


*How to execute the code*
-	Upload the notebook to google colab
-	Access the dataset folder through: 
https://drive.google.com/drive/folders/1LvikVVOEhEgD_et5EfhUur783lPmTjd-?usp=sharing
-	Run the code

  
The workflow consists of:

**1-	Data cleaning:**

The original dataset contains inconsistent product names, typos, and comments. Rapidfuzz was used to compare the names in the transaction against a standardized product names. fuzz.ratio() measures string similarity to find potential matches.
As some comments have high similarities with the reference products, Rapidfuzz was also used to remove them by matching a reference comments list. The items having similarity score with the comment more than 0.85 were removed.
After filtering, the transaction product names are replaced with the reference 


**2-	Machine learning model application:** 

The TransactionEncoder from mlxtend converts the cleaned dataset into a Boolean matrix. The rows represent transactions, and the columns represent a product. If the product appears in the transaction, it indicates “True”.
The apriori algorithm identifies frequent combinations of products based on their occurrence, and generate association rules. Here are the parameter selections: 
-	minimum support: 50/len(df2): retains combinations that appears at least 50 times for statistical significance
-	minimum confidence: there are no universal rules but many papers report using confidence ranging from 30-70% without specifying why. 30% is used in this project to keep potential useful rules.
  
Three metrics are used to evaluate the generated association rules:
-	support: measures the proportion of transactions containing both the antecedent and the consequent (the antecedent is the first product(s) a customer buy, the consequent is the second product(s) the customer buys in the same transaction)
-	confidence: measures the probability of a transaction containing the consequent, given that it contains the antecedent
-	lift: measures how much more frequently 2 products occur together compared to separately. A lift greater than 1 indicates a positive association.

**3-	Business interpretation:**

There are no universal benchmarks for confidence and lift, but the analysis can have 2 business applications:
-	Product bundling: Rules with a relatively high support and lift greater than 1 can be bundled together. The combinations occur frequently enough to be applied generally.
-	Additional-item recommendations: Rules with a relatively high confidence and a lift greater than 1 can support additional-item recommendations. When a customer orders the antecedent, the employee can suggest the corresponding consequent.

**Streamlit app:**

https://rcel506-sarita.streamlit.app/
