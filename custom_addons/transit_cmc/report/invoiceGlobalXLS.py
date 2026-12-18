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
import time
from openerp.report import report_sxw
from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xls.utils import rowcol_to_cell
from openerp.tools.translate import _

class invoice_global_arap_print_xls(report_sxw.rml_parse):

   def __init__(self, cr, uid,name, context):
        super(invoice_global_arap_print_xls, self).__init__(cr, uid, name,context=context)
        self.localcontext.update({
            'time': time,
            'datetime':datetime,
            
        })

class invoice_global_xls(report_xls):
	def generate_xls_report(self, _p, _xs, data, objects, wb):
		datas= _p['data']['form']

		start_date=datas['date_from']
		end_date=datas['date_to']
		if datas['state_id']:
			region=datas['state_id'][0]
		else:
			region=False
        
		report_name = "Invoice Global Resident"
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
		if region:
			periode='Du: '+ date1 +' Au: ' + date2 + ' Region: '+ datas['state_id'][1]
		else:
			periode='Du: '+ date1 +' Au: ' + date2

		c_specs = [  ('report_name', 3, 0, 'text', "Invoice Global %s" % periode),    ]
		row_data = self.xls_row_template(c_specs, ['report_name'])
		row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=cell_style)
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
		c_specs.append(('article', 1, 20, 'text', _('Title NGP'), None, rh_cell_style_center))
		c_specs.append(('code', 1, 20, 'text', _('Code NGP'), None, rh_cell_style_center))
		c_specs.append(('quanity', 1, 20, 'text', _('Quantity'), None, rh_cell_style_center))
		c_specs.append(('value', 1, 20, 'text', _('Value compagny currency'), None, rh_cell_style_center))
		row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
		row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rh_cell_style,set_column_size=True)
		ws.set_horz_split_pos(row_pos)
		if region:
			sqlstr="""select
				code_ngp.name,
				product_template.code_ngp,
				sum(account_invoice_line.quantity),
				sum(account_invoice_line.price_subtotal*(account_invoice.sale_rate))
				from account_invoice,
				res_partner,
				account_invoice_line,
				product_product,
				product_template,
				product_category
			  left join code_ngp on (code_ngp.categ_id=product_category.id)
			  where account_invoice.partner_id = res_partner.id
				and account_invoice_line.product_id = product_product.id
				and product_product.product_tmpl_id = product_template.id
				and product_template.categ_id = product_category.id
				and res_partner.resident = 'R'
				and res_partner.state_id = %s
				and account_invoice.id = account_invoice_line.invoice_id
				and account_invoice.id in (select distinct(stock_picking.invoice_id)
								from stock_picking, account_invoice
								where stock_picking.type_declaration='fin_mois'
								and stock_picking.invoice_id= account_invoice.id
								and account_invoice.date_invoice>= %s
								and account_invoice.date_invoice<= %s
								and account_invoice.type='out_invoice'
								and (account_invoice.state='open' or account_invoice.state='paid'))
			  group by
				  product_template.code_ngp,
				  code_ngp.name
			  order by product_template.code_ngp

			"""
			self.cr.execute(sqlstr, (region, start_date,end_date, ))
		else:
			sqlstr="""select
				code_ngp.name,
				product_template.code_ngp,
				sum(account_invoice_line.quantity),
				sum(account_invoice_line.price_subtotal*(account_invoice.sale_rate))
				from account_invoice,
				res_partner,
				account_invoice_line,
				product_product,
				product_template,
				product_category
			  left join code_ngp on (code_ngp.categ_id=product_category.id)
			  where account_invoice.partner_id = res_partner.id
				and account_invoice_line.product_id = product_product.id
				and product_product.product_tmpl_id = product_template.id
				and product_template.categ_id = product_category.id
				and res_partner.resident = 'R'
				and account_invoice.id = account_invoice_line.invoice_id
				and account_invoice.id in (select distinct(stock_picking.invoice_id)
								from stock_picking, account_invoice
								where stock_picking.type_declaration='fin_mois'
								and stock_picking.invoice_id= account_invoice.id
								and account_invoice.date_invoice>= %s
								and account_invoice.date_invoice<= %s
								and account_invoice.type='out_invoice'
								and (account_invoice.state='open' or account_invoice.state='paid'))
			  group by
				  product_template.code_ngp,
				  code_ngp.name
			  order by product_template.code_ngp

			"""
			self.cr.execute(sqlstr, (start_date,end_date, ))
		i=0
		for valeur in self.cr.fetchall():
			c_specs=[]
			c_specs.append((valeur[0], 1, 20, 'text', valeur[0], None, valu_cell_style_center))
			c_specs.append((valeur[1], 1, 20, 'text', valeur[1], None, valu_cell_style_center))
			c_specs.append((valeur[2], 1, 20, 'number', valeur[2], None, valu_cell_style_center))
			c_specs.append((valeur[3], 1, 20, 'number', valeur[3], None, valu_cell_style_center))
			i+=1
			row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
			row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=value_cell_style,set_column_size=True)
			ws.set_horz_split_pos(row_pos)

		#Total
		rt_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
		rt_cell_style_right = xlwt.easyxf(rt_cell_format + _xs['center'])
		rt_cell_style_decimal = xlwt.easyxf( rt_cell_format + _xs['center'], decimal_format)
		absl_cnt = i
		j=1
		c_specs = [('empty', 1, 0, 'text', 'Total')]
		for val in range(2):
			amount_start = rowcol_to_cell(row_pos - absl_cnt, j)
			amount_stop = rowcol_to_cell(row_pos - 1, j)
			total_formula = 'SUM(%s:%s)' % (amount_start, amount_stop)
			j+=1
		c_specs += [('total_1', 1, 0, 'text', '---',   None, valu_cell_style_center), ]
		c_specs += [('total_2', 1, 0, 'number', None,   total_formula, rt_cell_style_decimal), ]
		j=1
		for val in range(3):
			amount_start = rowcol_to_cell(row_pos - absl_cnt, j)
			amount_stop = rowcol_to_cell(row_pos - 1, j)
			total_formula = 'SUM(%s:%s)' % (amount_start, amount_stop)
			j+=1
		c_specs += [('total_3', 1, 0, 'number', None,   total_formula, rt_cell_style_decimal), ]

		row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
		row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rt_cell_style_right)


		report_name = "Invoice Global Not Resident"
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
		c_specs = [  ('report_name', 3, 0, 'text', "Invoice Global %s" % periode ),    ]
		row_data = self.xls_row_template(c_specs, ['report_name'])
		row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=cell_style)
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
		c_specs.append(('article', 1, 20, 'text', _('Title NGP'), None, rh_cell_style_center))
		c_specs.append(('code', 1, 20, 'text', _('Code NGP'), None, rh_cell_style_center))
		c_specs.append(('quanity', 1, 20, 'text', _('Quantity'), None, rh_cell_style_center))
		c_specs.append(('value', 1, 20, 'text', _('Value invoice currency'), None, rh_cell_style_center))
		row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
		row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rh_cell_style,set_column_size=True)
		ws.set_horz_split_pos(row_pos)
		if (region):
			sqlstr="""select
					code_ngp.name,
					product_template.code_ngp,
					sum(account_invoice_line.quantity),
					sum(account_invoice_line.price_subtotal)
					from account_invoice,
					res_partner,
					account_invoice_line,
					product_product,
					product_template,
					product_category
				  left join code_ngp on (code_ngp.categ_id=product_category.id)
				  where account_invoice.partner_id = res_partner.id
					and account_invoice_line.product_id = product_product.id
					and product_product.product_tmpl_id = product_template.id
					and product_template.categ_id = product_category.id
					and res_partner.resident = 'N'
					and res_partner.state_id = %s
					and account_invoice.id = account_invoice_line.invoice_id
					and account_invoice.id in (select distinct(stock_picking.invoice_id)
									from stock_picking, account_invoice
									where stock_picking.type_declaration='fin_mois'
									and stock_picking.invoice_id= account_invoice.id
									and account_invoice.date_invoice>= %s
									and account_invoice.date_invoice<= %s
									and account_invoice.type='out_invoice'
									and (account_invoice.state='open' or account_invoice.state='paid'))
				  group by
					  product_template.code_ngp,
					  code_ngp.name
				  order by product_template.code_ngp

			"""
			self.cr.execute(sqlstr, (region, start_date,end_date, ))

		else:
			sqlstr="""select
				code_ngp.name,
				product_template.code_ngp,
				sum(account_invoice_line.quantity),
				sum(account_invoice_line.price_subtotal)
				from account_invoice,
				res_partner,
				account_invoice_line,
				product_product,
				product_template,
				product_category
			  left join code_ngp on (code_ngp.categ_id=product_category.id)
			  where account_invoice.partner_id = res_partner.id
				and account_invoice_line.product_id = product_product.id
				and product_product.product_tmpl_id = product_template.id
				and product_template.categ_id = product_category.id
				and res_partner.resident = 'N'
				and account_invoice.id = account_invoice_line.invoice_id
				and account_invoice.id in (select distinct(stock_picking.invoice_id)
								from stock_picking, account_invoice
								where stock_picking.type_declaration='fin_mois'
								and stock_picking.invoice_id= account_invoice.id
								and account_invoice.date_invoice>= %s
								and account_invoice.date_invoice<= %s
								and account_invoice.type='out_invoice'
								and (account_invoice.state='open' or account_invoice.state='paid'))
			  group by
				  product_template.code_ngp,
				  code_ngp.name
			  order by product_template.code_ngp

				"""
			self.cr.execute(sqlstr, (start_date,end_date, ))
		i=0
		for valeur in self.cr.fetchall():
			c_specs=[]
			c_specs.append((valeur[0], 1, 20, 'text', valeur[0], None, valu_cell_style_center))
			c_specs.append((valeur[1], 1, 20, 'text', valeur[1], None, valu_cell_style_center))
			c_specs.append((valeur[2], 1, 20, 'number', valeur[2], None, valu_cell_style_center))
			c_specs.append((valeur[3], 1, 20, 'number', valeur[3], None, valu_cell_style_center))
			i+=1
			row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
			row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=value_cell_style,set_column_size=True)
			ws.set_horz_split_pos(row_pos)
		#Total
		rt_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
		rt_cell_style_right = xlwt.easyxf(rt_cell_format + _xs['center'])
		rt_cell_style_decimal = xlwt.easyxf( rt_cell_format + _xs['center'], decimal_format)
		absl_cnt = i
		j=1
		c_specs = [('empty', 1, 0, 'text', 'Total')]
		for val in range(2):
			amount_start = rowcol_to_cell(row_pos - absl_cnt, j)
			amount_stop = rowcol_to_cell(row_pos - 1, j)
			total_formula = 'SUM(%s:%s)' % (amount_start, amount_stop)
			j+=1
		c_specs += [('total_1', 1, 0, 'text', '---',   None, valu_cell_style_center), ]
		c_specs += [('total_2', 1, 0, 'number', None,   total_formula, rt_cell_style_decimal), ]
		j=1
		for val in range(3):
			amount_start = rowcol_to_cell(row_pos - absl_cnt, j)
			amount_stop = rowcol_to_cell(row_pos - 1, j)
			total_formula = 'SUM(%s:%s)' % (amount_start, amount_stop)
			j+=1
		c_specs += [('total_3', 1, 0, 'number', None,   total_formula, rt_cell_style_decimal), ]
		row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
		row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rt_cell_style_right)

invoice_global_xls('report.invoiceGlobalXLS', 'account.invoice', parser=invoice_global_arap_print_xls)





