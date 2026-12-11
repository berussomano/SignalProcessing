def filtro_digital(pdc,nf,original_data,filtertype = 'low',show_filter = True, title = None,ylim = None, show_result = None,retorna_filtro = False):
    '''    
    FUNÇÃO PARA CRIAÇÃO DE FILTRO DIGITAL EM PYTHON. ATENÇÃO ÀS INSTRUCOES ABAIXO.
    Esse código é uma versão didática do filtro Butterworth (Butterworth, S. (1930). "On the Theory of Filter Amplifiers". Experimental Wireless and the Wireless Engineer. 7: 536–541.)
    Ao utilizar, cite: RUSSOMANO, Bernardo Rosalinski (2022). A relevância da variabilidade oceânica e atmosférica para o transporte de partículas ao sudeste do Brasil. 2022. 89 f. Trabalho de Conclusão de Curso (Graduação em Geofísica) - Universidade Federal Fluminense, Instituto de Geociências, Niterói, 2022.; Disponivel em: https://app.uff.br/riuff/handle/1/35474
    :)
    Inspirada no Matlab: funções butter+freqz+filtfilt

    ***
    pdc: int (Periodo de corte) OU tupla com (Periodo de corte inferior, Periodo de corte superior) se filtertype = 'band'
        Para filtrar com base no período, uma abordagem melhor para estudo de fenomenos de escala temporal de horas ou dias.
        EXEMPLO: Se tivermos 4 dados por dia e queremos atenuar 
        todas as oscilações com período menor que 3 dias (com o filtro 'low'), então usamos pdc = 3*4
        Se o dado for amostragem diária, então basta usar pdc = 3. 
        ATENÇÃO A FREQUENCIA DE NYQUIST: pdc deve ser maior que o dobro da unidade do dado. Por exemplo, se os dados tem dt=1 (como a sequencia [1,2,3,4,5,6,7,8,...]), o menor pdc que irá funcionar será pdc = 3. Além disso, se ele for metade do len do dado (len(original_data)/2) o filtro nao devera ficar bom, pois esbarrará em Nyquist. Quanto mais proximo (ao acima) de len(original_data)/2 , pior.
        
    nf: int (Numero de pesos final - Ordem final do filtro)
        Testar valores para não ocorrer o Fenômeno de Gibbs: observar na figura.
        Se a ordem for muito grande, o filtro vai estourar. Se ocorrer reduzir o valor de nf.
        Exemplo: começar com nf = 20 para um dado de amostragem diária
        
    filtertype: 'low','high'
        'low' for lowpass filter
        'high' for highpass filter
        'band' for bandpass
        
    original_data: pd.DataFrame or np.array (preferences)
        The data you want to filter

    ***
    HOW TO RUN:
    #RUNNING LOWPASS:
    filtro_digital(pdc=12,nf=20,original_data=x,filtertype='low')
    #RUNNING BANDPASS:
    filtro_digital(pdc=(5, 10),nf=20,original_data=x,filtertype='band')

    ***
    --- ENGLISH:
    FUNCTION FOR CREATING A DIGITAL FILTER IN PYTHON
    Equivalent to Matlab: butter+freqz+filtfilt functions
    ***
    pdc: int (Cut-off period)
        To filter based on the period, a better approach for studying phenomena with a temporal scale of hours or days.
        EXAMPLE: If we have 4 data points per day and want to attenuate 
        all oscillations with a period of less than 3 days (with the 'low' filter), then we use pdc = 3*4
        If the data is sampled daily, then just use pdc = 3.

    nf: int (Number of final weights - Final filter order)
        Test values to avoid the Gibbs Phenomenon: observe in the figure.
        If the order is too large, the filter will explode. If this occurs, reduce the value of nf.
        Example: start with nf = 20 for daily sampling data

    filtertype: 'low','high'
        'low' for lowpass filter
        'high' for highpass filter

    original_data: pd.DataFrame or np.array (preferences)
        The data you want to filter
    
    '''
    
    import matplotlib.pyplot as plt
    from pandas import DataFrame as DF
    from scipy.signal import butter, filtfilt,freqz
    np.seterr(divide='ignore', invalid='ignore')

    font_size = 14
    pi = np.pi
    fn = 1/2 #FREQUENCIA DE NYQUIST

    # if isinstance(pdc, tuple):
    #     p_low, p_high = pdc 
    #     fc = [1 / p_high, 1 / p_low] #FREQUENCIA DE CORTE
    #     print(fc)
    #     Wn = np.array(fc) / fn
    #     print(Wn)
        
    # else:
    #     fc = 1 / pdc #FREQUENCIA DE CORTE
    #     Wn = fc/fn #FREQUENCIA DE CORTE NORMALIZADA
    # #fc = 1/pdc #FREQUENCIA DE CORTE
    
    # ── DEFINIÇÃO DE Wn e filtertype ────────────────────────────────────────
    if isinstance(pdc, tuple):
        # pdc = (periodo_curto, periodo_longo)
        # Ex: pdc = (10, 30) → atenua tudo FORA do intervalo 10-30 unid. de tempo
        p_low, p_high = sorted(pdc)          # garante p_low < p_high

        if p_low <= 2:
            raise ValueError(
                f"pdc mínimo ({p_low}) deve ser > 2 amostras (limite de Nyquist). "
                f"Use p_low >= 3."
            )
        if p_high >= len(original_data) / 2:
            raise ValueError(
                f"pdc máximo ({p_high}) é grande demais para a série "
                f"(N={len(original_data)}). Use p_high < {len(original_data)//2}."
            )

        fc_low  = 1 / p_high                 # frequência mais baixa  (período maior)
        fc_high = 1 / p_low                  # frequência mais alta   (período menor)
        Wn = np.array([fc_low, fc_high]) / fn
        filtertype = 'bandpass'              # ← CORREÇÃO PRINCIPAL
    else:
        if pdc <= 2:
            raise ValueError(f"pdc ({pdc}) deve ser > 2 amostras (limite de Nyquist). !!!!!!!!!!!!!!!! Caso contrário, ira retornar ValueError")
        fc = 1 / pdc
        Wn = fc / fn


    #----------------------------------CRIAÇÃO DO FILTRO
    if show_filter == True:
        plt.figure(dpi=60)
        plt.gca().set_prop_cycle(plt.cycler('color', plt.cm.jet(np.linspace(0.1, 1, nf)))) #PARA PLOT EM ESCALA DE COR

    for n in range(1,nf):
        b, a = butter(N = n, 
                      Wn = Wn, #CUTTOF FREQUENCY #IF Wn IS A 2 ELEMENT VECTOR, RETURNS AN ORDER 2N BANDPASS FILTER W1<W<W2
                      btype = filtertype)#'low' : LOWPASS
        wl, hl = freqz(b, a) #CALCULA A RESPOSTA EM FREQUENCIA DO FILTRO BUTTER
        if show_filter == True:
            plt.semilogx(1/(fn*wl/pi) , abs(hl))

    if show_filter == True:
        plt.semilogx(1/(fn*wl/pi) , abs(hl) ,color='k') #ULTIMA CURVA, SERÁ O FILTRO IDEAL; EIXO X EM PERIODO
        #plt.semilogx((fn*wl/pi) , abs(hl) ,color='k')   #ULTIMA CURVA, SERÁ O FILTRO IDEAL; EIXO X EM FREQUENCIA (ROTAÇÕES POR [UNIDADE DE MEDIDA DO PERIODO])
        plt.xlabel('Period [PERIOD UNIT OF MEASUREMENT]',fontsize=font_size)
        plt.ylabel('Gain [WITHOUT DIMENSION]',fontsize=font_size)
        plt.xticks(fontsize=font_size)
        plt.yticks(fontsize=font_size)

    ##----------------------------------FILTRANDO O DADO
    #
    original_data = DF(original_data)
    filtered_data = filtfilt(b, a, original_data,axis=0, padtype='odd', padlen=3*(max(len(b),len(a))-1))
    #signal.filtfilt(B, A, ~np.isnan(values)) #TENTAR ISSO PARA FUNCIONAR COM NANs
    filtered_data = DF(filtered_data,index=original_data.index)
    #
    ##----------------------------------RESULTADO
    #
    if show_result:# != None:

        plt.figure(figsize=(17.5 , 5))
        plt.plot(original_data,color='gray',label = 'ORIGINAL DATA',lw=3,marker='o')
        plt.plot(filtered_data,color='k',label = 'FILTERED DATA',lw = 3,marker='o',alpha=0.7)
        plt.xticks(fontsize=font_size)
        plt.yticks(fontsize=font_size)
        plt.legend()
        plt.ylim(ylim)
        if title != None:
            plt.title(str(title))
    
        
    if retorna_filtro:
        eixoxfiltro = 1/(fn*wl/pi)
        eixoyfiltro = abs(hl)
        return filtered_data, eixoxfiltro, eixoyfiltro
    else:
        return filtered_data
