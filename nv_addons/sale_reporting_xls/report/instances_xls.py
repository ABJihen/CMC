# -*- coding: utf-8 -*-
import xlwt
from datetime import datetime
from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xls.utils import rowcol_to_cell
from openerp.addons.sale_reporting_xls.report.print_instances_xls import instances
from openerp.tools.translate import _
import time
import logging
logger = logging.getLogger(__name__)

class instances_xls(report_xls):
	column_sizes = [25, 15, 25, 15, 25, 30, 20, 30, 25, 25, 15, 15, 15, 15, 15, 15, 15, 25]
	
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
		c_specs = [('empty%s' % i, 1, c_sizes[i], 'text', None) for i in range(0, len(c_sizes))]
		row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
		row_pos = self.xls_write_row(ws, row_pos, row_data, set_column_size=True)
		
		c_specs = [  ('report_name', 18, 0, 'text', "Export Instances"),    ]
		row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
		cell_style = xlwt.easyxf(_xs['xls_title'] + _xs['bold'] + _xs['bottom']+ _xs['fill_blue']+ _xs['center'])
		row_pos = self.xls_write_row(ws, row_pos, row_data, cell_style)
		row_pos += 1
		
		regular_cell_format = _xs['borders_black']
		regular_cell_style = xlwt.easyxf(regular_cell_format)
		regular_cell_style_decimal = xlwt.easyxf(regular_cell_format + _xs['right'], num_format_str=report_xls.decimal_format)
		regular_cell_style_right = xlwt.easyxf(regular_cell_format + _xs['right'])
		regular_cell_style_left = xlwt.easyxf(regular_cell_format + _xs['left'])
		regular_cell_style_center = xlwt.easyxf(regular_cell_format + _xs['center'])
		logger.info('_p: %s',_p)
		#_xs['fill'] + _xs['borders_all'] + 
		cell_format = _xs['bold'] + _xs['borders_black'] + _xs['wrap'] + _xs['middle'] + _xs['fill']
		cell_style = xlwt.easyxf(cell_format)
		cell_style_right = xlwt.easyxf(cell_format + _xs['right'])
		cell_style_center = xlwt.easyxf(cell_format + _xs['center'])
		cell_style_left = xlwt.easyxf(cell_format + _xs['left'])									
		c_specs = [
				('number', 1, 0, 'text', _('Reference'), None, cell_style_center),  	
				('date', 1, 0, 'text', _('Date'), None, cell_style_center),			                		                  
			    ('partner', 1, 0, 'text', _('Partnaire'), None, cell_style_center), 
			    ('partner_ref', 1, 0, 'text', _('Ref Partnaire'), None, cell_style_center),            
			    ('salesman', 1, 0, 'text', _('Commercial'), None, cell_style_center),
			    ('product', 1, 0, 'text', _('Produit'), None, cell_style_center),
			    ('classe', 1, 0, 'text', _('Classe'), None, cell_style_center),
			    ('categ', 1, 0, 'text', _('Categorie'), None, cell_style_center),
			    ('supplier', 1, 0, 'text', _('Fournisseur'), None, cell_style_center),
			    ('contact', 1, 0, 'text', _('Contact'), None, cell_style_center),
			    ('product_uom_qty_sale', 1, 0, 'text', _('Quantite Commandee'), None, cell_style_center),
			    ('product_deliver_qty', 1, 0, 'text', _('Quantite Livree'), None, cell_style_center),
			    ('product_qty', 1, 0, 'text', _('Reste'), None, cell_style_center),
			    ('product_available_qty', 1, 0, 'text', _('Quantite en Stock'), None, cell_style_center),
			    ('confirmed_supplier_order', 1, 0, 'text', _('Quantite Commande Confirmee'), None, cell_style_center),
			    ('currency_list_price', 1, 0, 'text', _('Prix de Vente'), None, cell_style_center),
			    ('standard_price', 1, 0, 'text', _('Prix de Revient'), None, cell_style_center),
			    ('state', 1, 0, 'text', _('Etat'), None, cell_style_center),
			   
		]
		row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
		row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=cell_style)
		ws.set_horz_split_pos(row_pos)
		ws.set_vert_split_pos(1)

		for line in _p.getLines(objects)['lines']:
			#lines = _p.getLines(objects)['lines']
			#line= lines[0]		
			c_specs = [
                ('number', 1, 0, 'text', line['number'], None, regular_cell_style_left),  	  
			    ('date', 1, 0, 'text', time.strftime('%d/%m/%Y',time.strptime(line['date'], "%Y-%m-%d %H:%M:%S")), None, regular_cell_style_left),					                
			    ('partner', 1, 0, 'text', line['partner'], None, regular_cell_style_left),
			    ('partner_ref', 1, 0, 'text', line['ref'], None, regular_cell_style_left),            
			    ('salesman', 1, 0, 'text', line['salesman'], None, regular_cell_style_left),
			    ('product', 1, 0, 'text', line['product'], None, regular_cell_style_left),
			    ('classe', 1, 0, 'text', line['classe'], None, regular_cell_style_left),
			    ('categ', 1, 0, 'text', line['categ'], None, regular_cell_style_left),
			    ('supplier', 1, 0, 'text', line['supplier'], None, regular_cell_style_left),
			    ('contact', 1, 0, 'text', line['contact'], None, regular_cell_style_left),
			    ('product_uom_qty_sale', 1, 0, 'number', line['product_uom_qty_sale'], None, regular_cell_style_decimal),
			    ('product_deliver_qty', 1, 0, 'number', line['product_deliver_qty'], None, regular_cell_style_decimal),
			    ('product_qty', 1, 0, 'number', line['product_qty'], None, regular_cell_style_decimal),
			    ('product_available_qty', 1, 0, 'number', line['product_available_qty'], None, regular_cell_style_decimal),
			    ('confirmed_supplier_order', 1, 0, 'number', line['confirmed_supplier_order'], None, regular_cell_style_decimal),
			    ('currency_list_price', 1, 0, 'number', line['currency_list_price'], None, regular_cell_style_decimal),
			    ('standard_price', 1, 0, 'number', line['standard_price'], None, regular_cell_style_decimal),
			    ('state', 1, 0, 'text', line['state'], None, regular_cell_style_left),
			   
			]
			row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
			row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=cell_style)
			
			row_pos += 0


instances_xls('report.sale_reporting_xls.instances_xls', 'stock.move', parser=instances)