import pandas as pd
import os

# The course folder (the one that holds Datasets/), wherever the notebook is run from
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def cut_off_after_phrase(input_string, phrase):
    # Find the index of the phrase in the input string
    index = input_string.find(phrase)
    
    # If the phrase is found, cut off everything after it
    if index != -1:
        return input_string[:index + len(phrase)]
    else:
        # If the phrase is not found, return the original string
        return input_string


def BTOP50_data():
    '''
    Datasource: https://portal.barclayhedge.com/cgi-bin/indices/displayHfIndex.cgi?indexCat=Barclay-Investable-Benchmarks&indexName=BTOP50-Index

    It's possible this datasource has survivorship bias. Their website claims this is accounted for. Didn't look up methodology details. 
    The returns roughly match my expectation of riskfree rate + risk premium and outsized return during trending markets.
    
    '''
    result = REPO_ROOT
    BTOP50_path = os.path.join(result, "Datasets", "BTOP50_Index_historical_data.xls")

    CTA = pd.read_excel(BTOP50_path,header=1)
    CTA = CTA.rename(columns={'Jan':1,
                        'Feb':2,
                        'Mar':3,
                        'Apr':4,
                        'May':5,
                        'Jun':6,
                        'Jul':7,
                        'Aug':8,
                        'Sep':9,
                        'Oct':10,
                        'Nov':11,
                        'Dec':12,
                        'Unnamed: 0':'Date'})
    #the .iloc[:number] determines the years used
    CTA = CTA.iloc[:38]

    #the .iloc[:number] determines the last month of data
    CTA = CTA.set_index('Date').T.unstack().reset_index().iloc[:-1]

    CTA['level_1'] = CTA['level_1'].astype(str)

    CTA['Date'] = CTA['Date'].astype(str).str[:-2]

    CTA['Date'] = CTA['Date'] + '-' + CTA['level_1']

    CTA = CTA.drop(columns='level_1')

    CTA['Date'] = pd.to_datetime(CTA['Date'], format='%Y-%m')

    CTA = CTA.rename(columns={0:'CTA'})
    return CTA


def shiller_data():
    '''
    Datasource: http://www.econ.yale.edu/~shiller/data.htm

    Monthly total-return indexes after inflation: stocks, then 10-year bonds.
    Uses the course loaders, which correct two problems in the saved file:
    October labelled as January, and a false 13% jump in January 2022.
    '''
    import sys
    if REPO_ROOT not in sys.path:
        sys.path.insert(0, REPO_ROOT)
    import edu_data
    data = pd.concat([edu_data.stock_history(), edu_data.bond_history()], axis=1, join='inner')
    data.columns = ['Stock', 'Long Bonds']
    data.index.name = 'Date'
    return data


def international_stock_data():
    result = REPO_ROOT
    path = os.path.join(result, "Datasets", "JSTdatasetR6.xlsx")
    
    df = pd.read_excel(path)

    cols = ['year','country','cpi','bond_rate','bill_rate',
    'eq_tr','housing_tr','bond_tr','crisisJST']

    selected_data = df[cols]
    selected_data.rename(columns={'cpi':'inflation'},inplace=True)

    #turn cpi into inflation rate
    reduced = {}
    for country in selected_data['country'].unique():
        selected_data.loc[selected_data['country'] == country,'inflation'] = selected_data.loc[selected_data['country'] == country,'inflation'].pct_change()
    
        eq_na_bool = selected_data.loc[selected_data['country'] == country,'eq_tr'].isna().cumprod()
        temp = selected_data.loc[selected_data['country'] == country].drop(eq_na_bool[eq_na_bool==1].index).copy(deep=True)
    
        inflation_na_bool = temp.loc[temp['country'] == country,'inflation'].isna().cumprod()
        reduced[country] = temp.loc[temp['country'] == country].drop(inflation_na_bool[inflation_na_bool==1].index)
    
    data = pd.concat(reduced.values())
    data['eq_tr'] = (data['eq_tr']+1) * (1/(1+data['inflation'])) - 1
    data['housing_tr'] = (data['housing_tr']+1) * (1/(1+data['inflation'])) - 1
    data['bond_tr'] = (data['bond_tr']+1) * (1/(1+data['inflation'])) - 1
    data['bond_rate'] = (data['bond_rate']+1) * (1/(1+data['inflation'])) - 1
    data['bill_rate'] = (data['bill_rate']+1) * (1/(1+data['inflation'])) - 1
    return data