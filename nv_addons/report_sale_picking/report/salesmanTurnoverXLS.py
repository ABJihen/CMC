# -*- encoding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#
#    Copyright (c) 2013-2015 Noviat nv/sa (www.noviat.com).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program. If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

try:
    import xlwt
except:
    xlwt = None
from datetime import datetime
from datetime import date
import time
from openerp.report import report_sxw
from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xls.utils import rowcol_to_cell
from openerp.tools.translate import _
from openerp import api

class salesman_turnover_arap_print_xls(report_sxw.rml_parse):

   def __init__(self, cr, uid,name, context):
        super(salesman_turnover_arap_print_xls, self).__init__(cr, uid, name,context=context)
        self.localcontext.update({
            'time': time,
            'datetime':datetime,
        })
class salesman_turnover_xls(report_xls):
    def generate_xls_report(self, _p, _xs, data, objects, wb):
        datas= data['form']
        if datas['salesman']:
            salesman_ids=[datas['salesman'][0]]
        else:
            salesman_ids=self.pool.get('res.partner').search(self.cr,self.uid,[('salesman','=','TRUE')],order='id')
        start_date=datas['from_date']
        end_date=datas['to_date']
        categ=self.pool.get('product.category').search(self.cr,self.uid,[('classe','=','TRUE'), ('name', 'not in', ['Services', 'All', 'Plastiques', 'Materiel Informatique', 'Immobilisation'])],order='id')

        for salesman in self.pool.get('res.partner').browse(self.cr,self.uid,salesman_ids):
            report_name = salesman.name
            ws = wb.add_sheet(report_name[:31])
            ws.panes_frozen = True
            ws.remove_splits = True
            ws.portrait = 0  # Landscape
            ws.fit_width_to_pages = 1
            row_pos = 1
            # set print header/footer
            ws.header_str = self.xls_headers['standard']
            ws.footer_str = self.xls_footers['standard']

            # Title
            date1=time.strftime('%d/%m/%Y',time.strptime(start_date, "%Y-%m-%d"))
            date2=time.strftime('%d/%m/%Y',time.strptime(end_date, "%Y-%m-%d"))
            cell_style = xlwt.easyxf('font: bold true, height 200;' + _xs['bottom']+ _xs['fill_blue'])
            periode='Du: '+ date1 +' Au: ' + date2
            if(datas['ca_currency']=='eur'):
                c_specs = [  ('report_name', 4, 0, 'text', "Chiffre d'affaire par classe en EUROS %s" % periode ),    ]
            else:
                c_specs = [  ('report_name', 4, 0, 'text', "Chiffre d'affaire par classe en DINARS %s" % periode ),    ]
            row_data = self.xls_row_template(c_specs, ['report_name'])
            row_pos = self.xls_write_row(
                ws, row_pos, row_data, row_style=cell_style)
            row_pos += 1
            # Column headers
            rh_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
            rh_cell_style = xlwt.easyxf(rh_cell_format)
            rh_cell_style_center = xlwt.easyxf(rh_cell_format + _xs['center'])
            rh_cell_fill_style_left = xlwt.easyxf(rh_cell_format + _xs['left'])
            valu_cell_format = _xs['borders_all']
            value_cell_style = xlwt.easyxf(valu_cell_format)
            decimal_format = '0.000'
            valu_cell_style_center = xlwt.easyxf(valu_cell_format + _xs['center'],num_format_str=decimal_format)
            lf_cell_format = _xs['bold'] + _xs['borders_all']
            rh_cell_style_left = xlwt.easyxf(lf_cell_format + _xs['left'])
            c_specs=[]
            c_specs.append(('client', 1, 20, 'text', _('Client'), None, rh_cell_fill_style_left))
            for category in self.pool.get('product.category').browse(self.cr,self.uid,categ):
                calsse_name=category.complete_name
                c_specs.append((category.id, 1, 20, 'text', calsse_name, None, rh_cell_style_center))

            c_specs.append(('ca_total', 1, 20, 'text', _('Total CA'), None, rh_cell_style_center))
            c_specs.append(('ca_global', 1, 20, 'text', _('CA global'), None, rh_cell_style_center))
            c_specs.append(('solde_client', 1, 20, 'text', _('Solde client'), None, rh_cell_style_center))
            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rh_cell_style,set_column_size=True)
            ws.set_horz_split_pos(row_pos)
            salesman_partner_rel_ids=self.pool.get('partner.categ.rel').search(self.cr,self.uid,[('salesman_id','=',salesman.id)],order='id')
            salesman_partner_ids=self.pool.get('partner.categ.rel').read(self.cr,self.uid,salesman_partner_rel_ids,['partner_id'])
            partner_ids=[]
            for salesman_partner in salesman_partner_ids:
                partner_ids.append(salesman_partner['partner_id'][0])
            partner_ids=set(partner_ids)
            for partner in self.pool.get('res.partner').browse(self.cr,self.uid,partner_ids):
                partner_name=partner.name
                c_specs=[]
                c_specs.append((partner.id, 1, 20, 'text', partner_name, None, rh_cell_style_left))
                ca_total = 0
                env = api.Environment(self.cr, 1, {})
                indicator_turnover_insurance = env['indicator.turnover.insurance'].search_read([('partner_id', '=', partner.id)], ['turnover'])
                ca_global = indicator_turnover_insurance[0]['turnover'] if indicator_turnover_insurance else None
                for classe in categ:
                    if(datas['ca_currency']=='eur'):
                        self.cr.execute("select sum(turnover) from report_salesman_turnover where partner_id =%s and salesman_id=%s and product_classe_id=%s and date >= %s and date <= %s group by product_classe_id ",(partner.id,salesman.id,classe,start_date,end_date))
                    else:
                        self.cr.execute("select sum(cc_turnover) from report_salesman_turnover where partner_id =%s and salesman_id=%s and product_classe_id=%s and date >= %s and date <= %s group by product_classe_id ",(partner.id,salesman.id,classe,start_date,end_date))

                    turnover= self.cr.fetchone()
                    if turnover:
                        turnover=turnover[0]
                    else:
                        turnover=0

                    ca_total = ca_total + turnover
                    c_specs.append((classe, 1, 20, 'number', turnover, None, valu_cell_style_center))

                c_specs.append(('ca_total', 1, 20, 'number', ca_total, None, valu_cell_style_center))
                c_specs.append(('ca_global', 1, 20, 'number', ca_global, None, valu_cell_style_center))
                datas['date_account']=date.today()
                c_specs.append(('solde_client', 1, 20, 'number', partner._get_compte_customer(datas), None, valu_cell_style_center))
                row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
                row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=value_cell_style,set_column_size=True)
                ws.set_horz_split_pos(row_pos)
            #Total
            rt_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
            rt_cell_style_right = xlwt.easyxf(rt_cell_format + _xs['center'])
            rt_cell_style_decimal = xlwt.easyxf( rt_cell_format + _xs['center'], decimal_format)
            absl_cnt = len(partner_ids)

            c_specs = [('empty', 1, 0, 'text', 'Total')]
            for i in range(len(categ) + 3):
                j = i + 1
                amount_start = rowcol_to_cell(row_pos - absl_cnt, j)
                amount_stop = rowcol_to_cell(row_pos - 1, j)
                total_formula = 'SUM(%s:%s)' % (amount_start, amount_stop)
                j+=1
                c_specs += [('total_%s' % j, 1, 0, 'number', None,   total_formula, rt_cell_style_decimal), ]
            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rt_cell_style_right)



salesman_turnover_xls(        'report.salesmanTurnoverXLS',
                              'report.salesman.categ.turnover.null',
                              parser=salesman_turnover_arap_print_xls)





