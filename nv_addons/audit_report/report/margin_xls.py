# -*- coding: utf-8 -*-
# Copyright 2009-2018 Noviat.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import xlwt
from datetime import datetime,date
#import numpy as np
#import pandas as pd
#import win32com.client as win32
#win32c = win32.constants

from dateutil.relativedelta import relativedelta

from openerp.exceptions import except_orm
#from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xlsx.report.report_xlsx import ReportXlsx
from openerp.addons.report_xls.utils import rowcol_to_cell, _render
from .report_margin_xls import report_margin
from openerp.tools.translate import translate

import logging
_logger = logging.getLogger(__name__)

_ir_translation_name = 'report.margin'


class report_margin_xls_parser(report_margin):

    def __init__(self, cr, uid, name, context):
        super(report_margin_xls_parser, self).__init__(
            cr, uid, name, context=context)
        p_obj = self.pool['res.partner']
        self.context = context
        wl_ov = p_obj._xls_arap_overview_fields(cr, uid, context)
        wl_ov1 = p_obj._xls_arap_head_fields(cr, uid, context)
        wl_ov2 = p_obj._xls_arap_class_fields(cr, uid, context)
        wl_ov3 = p_obj._xls_arap_partner_fields(cr, uid, context)
        tmpl_upd_ov = p_obj._xls_arap_overview_template(cr, uid, context)
        
        self.localcontext.update({
            'datetime': datetime,
            'base_list': wl_ov,
            'header_list': wl_ov1,
            'class_list': wl_ov2,
            'partner_list':wl_ov3,
            'template_updates_overview': tmpl_upd_ov,
            
            '_': self._,
        })

    def _(self, src):
        lang = self.context.get('lang', 'en_US')
        return translate(
            self.cr, _ir_translation_name, 'report', lang, src) or src


class report_margin_xls(ReportXlsx):

    def __init__(self, name, table, rml=False,
                 parser=False, header=True, store=False):
        super(report_margin_xls, self).__init__(
            name, table, rml, parser, header, store)
            

    def generate_xlsx_report(self, cr, uid, workbook, data, objects):
        date_to=objects[0].date_to.split("-")
        if objects[0].sp_filter=='CUSTOMER':
            
            if objects[0].company=='CMC':
                query_start=("SELECT * FROM get_sale_margin_customer_cmc('"+date_to[0]+"')")
            if objects[0].company=='CMCN':
                query_start=("SELECT * FROM get_sale_margin_customer_cmcn('"+date_to[0]+"')")
            if objects[0].company=='SOVEPACN':
                query_start=("SELECT * FROM get_sale_margin_customer_sovepacn('"+date_to[0]+"')")
            if objects[0].company=='SFEI':
                query_start=("SELECT * FROM get_sale_margin_customer_sfei('"+date_to[0]+"')")
            if objects[0].company=='ALL':
                query_start=("SELECT * FROM get_sale_margin_customer('"+date_to[0]+"') ORDER BY soc, annee")
                
            self.env.cr.execute(query_start)
            lines = self.env.cr.dictfetchall()
            report_name = 'BASE PAR CLIENT'
            sheet = workbook.add_worksheet(report_name[:31])
            bold = workbook.add_format({'bold': True})
            #date_format = workbook.add_format({'num_format': 'jj/mm/aaaa'})
            #currency_format = workbook.add_format({'num_format': '###0.000'})
            format1 = workbook.add_format({'bg_color': '#FCF600','font_color': '#BD1503','bold': True})
            header = workbook.add_format({'bg_color': '#269626','bold': True,'align': 'center','valign': 'vcenter','text_wrap': True,})
            sheet.freeze_panes(1, 1)
            sheet.set_row(0, 50)
            sheet.set_column(0, 0, 25)
            sheet.set_column(1, 8, 20)
            sheet.write(0, 0, 'SOCIETE', header)
            sheet.write(0, 1, 'ANNEE', header)
            sheet.write(0, 2, 'CLIENT', header)    
            sheet.write(0, 3, 'GROUPE / HORS GROUPE', header)    
            sheet.write(0, 4, 'TOTAL DES VENTES', header)     
            sheet.write(0, 5, 'TOTAL DES ACHATS', header)    
            sheet.write(0, 6, 'MARGE %', header)                   
            sheet.write(0, 7, 'MARGE DES VENTES', header)    
            sheet.write(0, 8, 'TOTAL VENTE / TOTAL ACHAT', header)     
    
            r_pos=1
            
            for obj in lines:         
                
                sheet.write(r_pos, 0, obj['soc'], bold)
                sheet.write(r_pos, 1, obj['annee'])
                sheet.write(r_pos, 2, obj['client'])
                sheet.write(r_pos, 3, obj['groupe'])
                sheet.write(r_pos, 4, obj['total_ventes'])
                sheet.write(r_pos, 5, obj['total_achat'])
                sheet.write(r_pos, 6, obj['marge'])
                sheet.write(r_pos, 7, '=E'+str(r_pos+1)+'-F'+str(r_pos+1))
                sheet.write(r_pos, 8, '=E'+str(r_pos+1)+'/F'+str(r_pos+1))
                
                r_pos=r_pos+1
                sheet.conditional_format('E1'+':G'+str(r_pos), {'type': 'cell',
                                                                 'criteria': 'less than',
                                                                 'value': 0,
                                                                 'format': format1})              
                sheet.autofilter('A1:G'+str(r_pos))
        elif objects[0].sp_filter=='CLASS':
            
            if objects[0].company=='CMC':
                query_start=("SELECT * FROM get_sale_margin_classe_cmc('"+date_to[0]+"')")
            if objects[0].company=='CMCN':
                query_start=("SELECT * FROM get_sale_margin_classe_cmcn('"+date_to[0]+"')")
            if objects[0].company=='SOVEPACN':
                query_start=("SELECT * FROM get_sale_margin_classe_sovepacn('"+date_to[0]+"')")
            if objects[0].company=='SFEI':
                query_start=("SELECT * FROM get_sale_margin_classe_sfei('"+date_to[0]+"')")
            if objects[0].company=='ALL':
                query_start=("SELECT * FROM get_sale_margin_classe('"+date_to[0]+"') ORDER BY soc, annee")
                
            self.env.cr.execute(query_start)
            lines = self.env.cr.dictfetchall()
            report_name = 'BASE PAR CLASSE'
            sheet = workbook.add_worksheet(report_name[:31])
            bold = workbook.add_format({'bold': True})
            #date_format = workbook.add_format({'num_format': 'jj/mm/aaaa'})
            #currency_format = workbook.add_format({'num_format': '###0.000'})
            format1 = workbook.add_format({'bg_color': '#FCF600','font_color': '#BD1503','bold': True})
            header = workbook.add_format({'bg_color': '#269626','bold': True,'align': 'center','valign': 'vcenter','text_wrap': True,})
            sheet.freeze_panes(1, 1)
            sheet.set_row(0, 50)
            sheet.set_column(0, 0, 25)
            sheet.set_column(1, 8, 20)
            sheet.write(0, 0, 'SOCIETE', header)
            sheet.write(0, 1, 'ANNEE', header)
            sheet.write(0, 2, 'CLASSE', header)    
            sheet.write(0, 3, 'GROUPE / HORS GROUPE', header)    
            sheet.write(0, 4, 'TOTAL DES VENTES', header)     
            sheet.write(0, 5, 'TOTAL DES ACHATS', header)    
            sheet.write(0, 6, 'MARGE %', header)                   
            sheet.write(0, 7, 'MARGE DES VENTES', header)    
            sheet.write(0, 8, 'TOTAL VENTE / TOTAL ACHAT', header)     
    
            r_pos=1
            
            for obj in lines:         
                
                sheet.write(r_pos, 0, obj['soc'], bold)
                sheet.write(r_pos, 1, obj['annee'])
                sheet.write(r_pos, 2, obj['classe'])
                sheet.write(r_pos, 3, obj['groupe'])
                sheet.write(r_pos, 4, obj['total_ventes'])
                sheet.write(r_pos, 5, obj['total_achat'])
                sheet.write(r_pos, 6, obj['marge'])
                sheet.write(r_pos, 7, '=E'+str(r_pos+1)+'-F'+str(r_pos+1))
                sheet.write(r_pos, 8, '=E'+str(r_pos+1)+'/F'+str(r_pos+1))
                
                r_pos=r_pos+1
                sheet.conditional_format('E1'+':G'+str(r_pos), {'type': 'cell',
                                                                 'criteria': 'less than',
                                                                 'value': 0,
                                                                 'format': format1})              
                sheet.autofilter('A1:G'+str(r_pos))
            
        else:
            if objects[0].company=='CMC':
                query_start=("SELECT * FROM public.get_sale_margin_cmc()")
            if objects[0].company=='CMCN':
                query_start=("SELECT * FROM public.get_sale_margin_cmcn()")
            if objects[0].company=='SOVEPACN':
                query_start=("SELECT * FROM public.get_sale_margin_sovepacn()")
            if objects[0].company=='SFEI':
                query_start=("SELECT * FROM public.get_sale_margin_sfei()")
            if objects[0].company=='ALL':
                query_start=("SELECT * FROM public.get_sale_margin() ORDER BY soc, date")
            self.env.cr.execute(query_start)
            lines = self.env.cr.dictfetchall()
            report_name = 'BASE'
            sheet = workbook.add_worksheet(report_name[:31])
            bold = workbook.add_format({'bold': True})
            #date_format = workbook.add_format({'num_format': 'jj/mm/aaaa'})
            #currency_format = workbook.add_format({'num_format': '###0.000'})
            format1 = workbook.add_format({'bg_color': '#FCF600','font_color': '#BD1503','bold': True})
            header = workbook.add_format({'bg_color': '#269626','bold': True,'align': 'center','valign': 'vcenter','text_wrap': True,})
            sheet.freeze_panes(1, 1)
            sheet.set_row(0, 50)
            sheet.set_column(0, 0, 30)
            sheet.set_column(1, 26, 20)
            sheet.write(0, 0, 'SOCIETE', header)
            sheet.write(0, 1, 'DATE', header)
            sheet.write(0, 2, 'FACTURE', header)    
            sheet.write(0, 3, 'CLIENT', header)    
            sheet.write(0, 4, 'GROUPE / HORS GROUPE', header)    
            sheet.write(0, 5, 'CLASSE', header)    
            sheet.write(0, 6, 'CATEGORIE', header)    
            sheet.write(0, 7, 'PRODUIT', header)    
            sheet.write(0, 8, 'PRIX DE VENTE', header)    
            sheet.write(0, 9, 'PRIX DE LISTE', header)    
            sheet.write(0, 10, 'PRIX DE REVIENT', header)    
            sheet.write(0, 11, 'COUT DE REVIENT', header)    
            sheet.write(0, 12, 'QUANTITE VENDUE', header)     
            sheet.write(0, 13, 'TOTAL DES VENTES', header)     
            sheet.write(0, 14, 'TOTAL DES ACHATS', header)    
            sheet.write(0, 15, 'DERNIER PRIX ACHAT', header)    
            sheet.write(0, 16, 'DERNIER COUT ACHAT', header)    
            sheet.write(0, 17, 'COMMERCIAL', header)    
            sheet.write(0, 18, 'FOURNISSEUR', header)   
            sheet.write(0, 19, 'MARGE %', header)    
            sheet.write(0, 20, 'MOIS', header)    
            sheet.write(0, 21, 'ANNEE', header)    
            sheet.write(0, 22, 'MARGE DES VENTES', header)    
            sheet.write(0, 23, 'MARGE DES VENTES CBC', header)    
            sheet.write(0, 24, 'TOTAL VENTE / TOTAL ACHAT', header)     
            sheet.write(0, 25, 'COUT REVIENT / PRIX REVIENT', header)    
            sheet.write(0, 26, 'TOTAL DES ACHATS 2', header)
    
            r_pos=1

            for obj in lines:         
                
                sheet.write(r_pos, 0, obj['soc'], bold)
                sheet.write(r_pos, 1, obj['date'])
                sheet.write(r_pos, 2, obj['ref'])
                sheet.write(r_pos, 3, obj['client'])
                sheet.write(r_pos, 4, obj['groupe'])
                sheet.write(r_pos, 5, obj['classe'])
                sheet.write(r_pos, 6, obj['categorie'])
                product=obj['produit']
                if obj['produit']=='[] ':
                    product=''
                sheet.write(r_pos, 7, product)
                sheet.write(r_pos, 8, obj['prix_vente'])
                sheet.write(r_pos, 9, obj['prix_liste'])
                sheet.write(r_pos, 10, obj['prix_revient'])
                sheet.write(r_pos, 11, obj['cout_revient'])
                sheet.write(r_pos, 12, obj['qty_vendu'])
                sheet.write(r_pos, 13, obj['total_ventes'])
                sheet.write(r_pos, 14, obj['total_achat'])
                sheet.write(r_pos, 15, obj['der_prix_achat'])
                sheet.write(r_pos, 16, obj['der_cout_achat'])
                sheet.write(r_pos, 17, obj['commercial'])
                sheet.write(r_pos, 18, obj['fournisserur'])
                sheet.write(r_pos, 19, obj['marge'])
                sheet.write(r_pos, 20, obj['mois'])
                sheet.write(r_pos, 21, obj['annee'])
                sheet.write(r_pos, 22, '=N'+str(r_pos+1)+'-O'+str(r_pos+1))
                sheet.write(r_pos, 23, '=N'+str(r_pos+1)+'-AA'+str(r_pos+1))
                sheet.write(r_pos, 24, '=N'+str(r_pos+1)+'/AA'+str(r_pos+1))
                sheet.write(r_pos, 25, '=L'+str(r_pos+1)+'/K'+str(r_pos+1))
                sheet.write(r_pos, 26, '=L'+str(r_pos+1)+'*M'+str(r_pos+1))
                
                r_pos=r_pos+1

                sheet.conditional_format('M1'+':O'+str(r_pos), {'type': 'cell',
                                                                 'criteria': 'less than',
                                                                 'value': 0,
                                                                 'format': format1})
                
                sheet.conditional_format('W1'+':X'+str(r_pos), {'type': 'cell',
                                                                 'criteria': 'less than',
                                                                 'value': 0,
                                                                 'format': format1})
                
                sheet.conditional_format('T1'+':T'+str(r_pos), {'type': 'cell',
                                                                 'criteria': 'less than',
                                                                 'value': 0,
                                                                 'format': format1})
                
                sheet.autofilter('A1:AA'+str(r_pos))
            
            '''data = [{'AREA': 'A', 'NAME': 'A','MONAT': 1, 'WERT': 2},
                    {'AREA': 'A', 'NAME': 'A','MONAT': 1, 'WERT': 3},
                    {'AREA': 'A', 'NAME': 'B','MONAT': 1, 'WERT': 2},
                    {'AREA': 'B', 'NAME': 'A','MONAT': 2, 'WERT': 1}]
            table = pd.DataFrame.from_records(data)
            sheet2=workbook.add_worksheet('pivot')'''
            '''pivot_tble=pd.pivot_table(table, index=['AREA','NAME'], values=['MONAT'],aggfunc=[np.sum],fill_value=0)
            flattened = pd.DataFrame(pivot_tble.to_records())
            
            _logger.info ("formulaire: %s", pivot_tble)
            _logger.info ("formulaire: %s", flattened.shape[1])
            _logger.info ("formulaire: %s", flattened.shape[0])
            _logger.info ("formulaire: %s", flattened.shape[1]-1)
            _logger.info ("formulaire: %s", flattened.columns.tolist())
            _logger.info ("formulaire: %s", flattened.values.tolist())'''
            
            '''sheet2.set_column(0, table.shape[1], 25)
            sheet2.add_table(0, 0, table.shape[0], table.shape[1]-1,
                             {'data': table.values.tolist(), 
                              'columns': [{'header': c} for c in table.columns.tolist()],
                              'style': 'Table Style Medium 9'})'''
            
            '''# Setup and call pivot_table
            ws2_name = 'pivot_table'
            sheet3=workbook.add_worksheet(ws2_name)
            
            pt_name = 'example'  # must be a string
            pt_rows = ['CLASSE']  # must be a list
            pt_cols = []  # must be a list
            pt_filters = ['SOCIETE','ANNEE']  # must be a list
            # [0]: field name [1]: pivot table column name [3]: calulation method [4]: number format
            pt_fields = [['TOTAL DES VENTES', 'price: mean', win32c.xlAverage, '$#,##0.000'],  # must be a list of lists
                         ['TOTAL DES VENTES', 'price: sum', win32c.xlSum, '$#,##0.000'],
                         ['TOTAL DES VENTES', 'price: count', win32c.xlCount, '0']]
            # pivot table location
            pt_loc = len(pt_filters) + 2
            
            # grab the pivot table source data
            pc = workbook.PivotCaches().Create(SourceType=win32c.xlDatabase, SourceData=sheet.UsedRange)
            
            # create the pivot table object
            pc.CreatePivotTable(TableDestination='pivot_table!R4C1', TableName=pt_name)
        
            # selecte the pivot table work sheet and location to create the pivot table
            sheet3.Select()
            sheet3.Cells(pt_loc, 1).Select()
        
            # Sets the rows, columns and filters of the pivot table
            for field_list, field_r in ((pt_filters, win32c.xlPageField), (pt_rows, win32c.xlRowField), (pt_cols, win32c.xlColumnField)):
                for i, value in enumerate(field_list):
                    sheet3.PivotTables(pt_name).PivotFields(value).Orientation = field_r
                    sheet3.PivotTables(pt_name).PivotFields(value).Position = i + 1
        
            # Sets the Values of the pivot table
            for field in pt_fields:
                sheet3.PivotTables(pt_name).AddDataField(sheet3.PivotTables(pt_name).PivotFields(field[0]), field[1], field[2]).NumberFormat = field[3]
        
            # Visiblity True or Valse
            sheet3.PivotTables(pt_name).ShowValuesRow = True
            sheet3.PivotTables(pt_name).ColumnGrand = True'''
    
report_margin_xls(
    'report.report.margin.xls',
    'margin.report.wizard',
    parser=report_margin_xls_parser)
