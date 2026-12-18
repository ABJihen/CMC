# -*- coding: utf-8 -*-
import xlwt
from datetime import datetime
from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xls.utils import rowcol_to_cell
from openerp.addons.account_overdue.report.print_overdue_payment \
    import overdue_payment
from openerp.tools.translate import _
import time

class overdue_payment_xls(report_xls):
    column_sizes = [15, 15, 25, 15, 20, 20, 20, 15, 15]

    def generate_xls_report(self, _p, _xs, data, objects, wb):
		# Initialisations
		ws = wb.add_sheet('name')
		ws.panes_frozen = True
		ws.remove_splits = True
		ws.portrait = 0  # Landscape
		ws.fit_width_to_pages = 1
		row_pos = 0

		# set print header/footer
		ws.header_str = self.xls_headers['standard']
		ws.footer_str = self.xls_footers['standard']

		c_sizes = self.column_sizes
		c_specs = [('empty%s' % i, 1, c_sizes[i], 'text', None)
		           for i in range(0, len(c_sizes))]
		row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
		row_pos = self.xls_write_row(ws, row_pos, row_data, set_column_size=True)

		c_specs = [  ('report_name', 9, 0, 'text', "Factures non réglées"),    ]
		row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])        
		cell_style = xlwt.easyxf(_xs['xls_title'] + _xs['bold'] + _xs['bottom']+ _xs['fill_blue'])
		row_pos = self.xls_write_row(ws, row_pos, row_data, cell_style)
		row_pos += 1

		regular_cell_format = _xs['borders_all']
		regular_cell_style = xlwt.easyxf(regular_cell_format)
		regular_cell_style_decimal = xlwt.easyxf(regular_cell_format + _xs['right'], num_format_str=report_xls.decimal_format)
		regular_cell_style_right = xlwt.easyxf(regular_cell_format + _xs['right'])
		regular_cell_style_center = xlwt.easyxf(regular_cell_format + _xs['center'])

		for current_partner in objects:
			lines = _p.getLines(current_partner)['lines']
			totals =  _p.getLines(current_partner)['totals']

			cell_format = _xs['xls_title'] + _xs['bold'] + _xs['fill'] + _xs['borders_all']
			cell_style = xlwt.easyxf(cell_format)
			c_specs = [('partner_name', 9, 0, 'text', current_partner.name), ]
			row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
			row_pos = self.xls_write_row(ws, row_pos, row_data, cell_style)


		    
			cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all'] + _xs['wrap'] + _xs['top']
			cell_style = xlwt.easyxf(cell_format)
			cell_style_right = xlwt.easyxf(cell_format + _xs['right'])
			cell_style_center = xlwt.easyxf(cell_format + _xs['center'])
			cell_style_left = xlwt.easyxf(cell_format + _xs['left'])
			c_specs = [
			    ('date', 1, 0, 'text', _('Date'), None, cell_style_center),
			    ('invoice_number', 1, 0, 'text', _('Fact. no'), None, cell_style_center),            
			    ('payment_term', 1, 0, 'text', _('Conditions de règlement'), None, cell_style_center),            
			    ('date_maturity', 1, 0, 'text', _('Echéance'), None, cell_style_center),
			    ('amount', 1, 0, 'text', _('Montant'), None, cell_style_center),
			    ('amount_paid', 1, 0, 'text', _('Payé'), None, cell_style_center),
			    ('amount_residual', 1, 0, 'text', _('Ouvert'), None, cell_style_center),
			    ('currency', 1, 0, 'text', _('Devise'), None, cell_style_center),
			    ('od_days', 1, 0, 'text', _('Jours'), None, cell_style_center),
			]
			row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
			row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=cell_style)

			for line in lines:
				currency = line['currency']
				if line['date']:
				    c_specs = [('date', 1, 0, 'text', time.strftime('%d/%m/%Y',time.strptime(line['date'], "%Y-%m-%d")), None, regular_cell_style_center)]
				else:
				    c_specs = [('date', 1, 0, 'text', '', None, regular_cell_style_center)]

				c_specs += [
				    ('invoice_number', 1, 0, 'text', line['invoice_number'], None, regular_cell_style_center),            
				    ('payment_term', 1, 0, 'text', line['payment_term'], None, regular_cell_style_center),
				    ]

				if line['date_maturity']:
				    c_specs += [('date_maturity', 1, 0, 'text', time.strftime('%d/%m/%Y',time.strptime(line['date_maturity'], "%Y-%m-%d")), None, regular_cell_style_center)]
				else:
				    c_specs += [('date_maturity', 1, 0, 'text', '', None, regular_cell_style_center)]

				c_specs += [
				    ('amount', 1, 0, 'number', line['amount'], None, regular_cell_style_decimal),
				    ('amount_paid', 1, 0, 'number', line['amount_paid'], None, regular_cell_style_decimal),
				    ('amount_residual', 1, 0, 'number', line['amount_residual'], None, regular_cell_style_decimal),
				    ('currency', 1, 0, 'text', currency.symbol, None, regular_cell_style_center),
				    ('od_days', 1, 0, 'text', line['od_days'], None, regular_cell_style_center),
				]

				row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
				row_pos = self.xls_write_row(ws, row_pos, row_data, regular_cell_style)
			
			currency = totals[0]['currency']
			c_specs = [
			    ('cell_span_1', 3, 0, 'text', '', None, cell_style_center),            
			    ('total', 1, 0, 'text', _('Total'), None, cell_style_center),
			    ('total_amount', 1, 0, 'number', totals[0]['total_amount'], None, cell_style_right),
			    ('total_paid', 1, 0, 'number', totals[0]['total_paid'], None, cell_style_right),
			    ('total_residual', 1, 0, 'number', totals[0]['total_residual'], None, cell_style_right),
			    ('total_currency', 1, 0, 'text', currency.symbol, None, cell_style_center),
			    ('cell_span_2', 1, 0, 'text', '', None, cell_style_center),
			]
			row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
			row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=cell_style)
			
			row_pos += 1

			c_specs = [
			    ('total_overdue_label', 2, 0, 'text', _('Montant total échu'), None, cell_style_center),            
			    ('total_overdue', 1, 0, 'number', totals[0]['total_overdue'], None, cell_style_center),
			    ('total_currency', 1, 0, 'text', currency.symbol, None, cell_style_center),
			]
			row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
			row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=cell_style)
			row_pos += 2


overdue_payment_xls('report.account_overdue_xls.overdue_payment_xls', 'res.partner', parser=overdue_payment)