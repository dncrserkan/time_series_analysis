import pandas as pd
from itertools import product
import arch                        # .unitroot ADF - PhillipsPerron - KPSS
import arch.unitroot               # for compliance


def UnitRootTest(series, 
                 tests=['ADF', 'PP', 'KPSS'], # 'PP' 'ZA'
                 trends=['ct', 'c', 'n'], 
                 alpha=0.05, 
                 show_significant_params=False):
    

    # CHECK DATA
    if type(series) == pd.core.frame.DataFrame:
        cols = series.columns
        series = [ series.loc[:,col] for col in cols ]
    elif  type(series) == pd.core.series.Series:
        series = [ series ]
    else:
        print('INVALID DATA')


    # GET TESTS 
    select_test = {'ADF'  : arch.unitroot.unitroot.ADF,
                   'PP'   : arch.unitroot.unitroot.PhillipsPerron,
                   'KPSS' : arch.unitroot.unitroot.KPSS,
                   'ZA'   : arch.unitroot.unitroot.ZivotAndrews
                  }
    tests = [(t, select_test[t]) for t in tests]
    

    # CONTAINER FOR RESULTS
    results = {'Variable':[],      'Applied Test':[], 
               'Test-pval':[],     'Test Null Hypothesis':[], 
               'Test Result':[],   'Trend Type':[], 
               'Trend p-val':[], 
              }
    if show_significant_params:
        results['Parameters'] = [],
        results['Non-Significant Params'] = []
    

    # APPLY TESTS
    for values, (test, apply), trend in product(series, tests, trends):
        if test in['KPSS', 'ZA'] and trend == 'n':
            continue
        
        results['Variable'].append(values.name)
        res = apply(values, trend=trend)
        
        results['Applied Test'].append(test)
        results['Test-pval'].append(round(res.pvalue, 3))
        results['Test Null Hypothesis'].append(res.null_hypothesis)
        results['Test Result'].append(True if res.pvalue > alpha else False)
                
        results['Trend Type'].append(trend)
        if trend == 'ct' and test not in['KPSS', 'ZA']:
            results['Trend p-val'].append(float(str(res.regression.summary().tables[1][-1][-3])))
        else:
            results['Trend p-val'].append('')  # np.nan - pd.NA


        if show_significant_params:
            if test in['KPSS', 'ZA']:
                results['Parameters'].append('')
                results['Non-Significant Params'].append('')
            else:    
                results['Parameters'].append(len(res.regression.pvalues))
                counter = 0
                for pval in res.regression.pvalues:
                    if pval > alpha:
                        counter += 1
                results['Non-Significant Params'].append(counter)


    return pd.DataFrame(results)


if __name__ == '__main__':
    # IS NEEDED
    pass