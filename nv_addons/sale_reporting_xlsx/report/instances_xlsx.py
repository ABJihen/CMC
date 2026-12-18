# -*- coding: utf-8 -*-
import xlwt
from datetime import datetime
#from openerp.addons.report_xlsx.utils import rowcol_to_cell
from openerp import models, fields, api, _
import time
import logging
_logger = logging.getLogger(__name__)

try:
	from openerp.addons.report_xlsx.report.report_xlsx import ReportXlsx
except ImportError:
	class ReportXlsx(object):
		def __init__(self, *args, **kwargs):
			pass

class instances_xlsx(ReportXlsx):
	_description = 'Instances'
	
	def GetData(self):
		#_logger.info('self.env: %s', self.env['order.customer.analysis'].data['lines'])
		return self.env['order.customer.analysis'].data['lines']
	
	def generate_xlsx_report(self, cr, uid, workbook, lines, wiz):
		#datas = self.GetData()
		#_logger.info('datas: %s', datas)
		
		#_logger.info('wiz: %s', wiz)
		mv_lines=lines[0]
		#_logger.info('lines: %s', len(mv_lines))
		report_name = 'Export Instances'
		sheet = workbook.add_worksheet(report_name[:31])
		sheet.freeze_panes(1, 1)
		bold = workbook.add_format({'bold': True, 'text_wrap': True, 'border':1})
		normal = workbook.add_format({'text_wrap': True, 'border':1})
		header = workbook.add_format({'bold': True, 
										'font_size': 12, 
										'align': 'center', 
										'valign': 'vcenter', 
										'bg_color': '#3E98E8',
										'text_wrap': True,
										'border':1 })
		eur_format=workbook.add_format({'num_format': '#,##0.00', 'border':1, 'align': 'right'})
		tnd_format=workbook.add_format({'num_format': '#,##0.000', 'border':1, 'align': 'right'})
		#[25, 15, 25, 15, 25, 30, 20, 30, 25, 25, 15, 15, 15, 15, 15, 15, 15, 25]
		sheet.set_column(0, 0, 25)
		sheet.set_column(1, 1, 15)
		sheet.set_column(2, 2, 25)
		sheet.set_column(3, 3, 15)
		sheet.set_column(4, 4, 25)
		sheet.set_column(5, 5, 30)
		sheet.set_column(6, 6, 20)
		sheet.set_column(7, 7, 30)
		sheet.set_column(8, 8, 25)
		sheet.set_column(9, 9, 25)
		sheet.set_column(10, 10, 15)
		sheet.set_column(11, 11, 15)
		sheet.set_column(12, 12, 15)
		sheet.set_column(13, 13, 15)
		sheet.set_column(14, 14, 15)
		sheet.set_column(15, 15, 15)
		sheet.set_column(16, 16, 15)
		sheet.set_column(17, 17, 30)
		row_pos=0
		col_pos=0
		sheet.write(row_pos, col_pos, _('Reference'), header)
		sheet.write(row_pos, col_pos+1, _('Date'), header)
		sheet.write(row_pos, col_pos+2, _('Partnaire'), header)
		sheet.write(row_pos, col_pos+3, _('Ref Partnaire'), header)
		sheet.write(row_pos, col_pos+4, _('Commercial'), header)
		sheet.write(row_pos, col_pos+5, _('Produit'), header)
		sheet.write(row_pos, col_pos+6, _('Classe'), header)
		sheet.write(row_pos, col_pos+7, _('Categorie'), header)
		sheet.write(row_pos, col_pos+8, _('Fournisseur'), header)
		sheet.write(row_pos, col_pos+9, _('Contact'), header)
		sheet.write(row_pos, col_pos+10, _('Quantite Commandee'), header)
		sheet.write(row_pos, col_pos+11, _('Quantite Livree'), header)
		sheet.write(row_pos, col_pos+12, _('Reste'), header)
		sheet.write(row_pos, col_pos+13, _('Quantite en Stock'), header)
		sheet.write(row_pos, col_pos+14, _('Quantite Commande Confirmee'), header)
		sheet.write(row_pos, col_pos+15, _('Prix de Vente'), header)
		sheet.write(row_pos, col_pos+16, _('Prix de Revient'), header)
		sheet.write(row_pos, col_pos+17, _('Etat'), header)
		row_pos+=1
		for line in mv_lines:			
			# One sheet by partner
			#_logger.info('line: %s', line)
			sheet.write(row_pos, col_pos, line['number'], bold)
			sheet.write(row_pos, col_pos+1, line['date'], normal)
			sheet.write(row_pos, col_pos+2, line['partner'], bold)
			sheet.write(row_pos, col_pos+3, line['partner_ref'], normal)
			sheet.write(row_pos, col_pos+4, line['salesman'], normal)
			sheet.write(row_pos, col_pos+5, line['product'], normal)
			sheet.write(row_pos, col_pos+6, line['classe'], normal)
			sheet.write(row_pos, col_pos+7, line['category'], normal)
			sheet.write(row_pos, col_pos+8, line['supplier'], normal)
			sheet.write(row_pos, col_pos+9, line['contact'], normal)
			sheet.write(row_pos, col_pos+10, line['product_qty_sale'], eur_format)
			sheet.write(row_pos, col_pos+11, line['product_deliver_qty'], eur_format)
			sheet.write(row_pos, col_pos+12, line['product_qty'], eur_format)
			sheet.write(row_pos, col_pos+13, line['product_available_qty'], eur_format)
			sheet.write(row_pos, col_pos+14, line['confirmed_supplier_order'], eur_format)
			sheet.write(row_pos, col_pos+15, line['currency_list_price'],eur_format)
			sheet.write(row_pos, col_pos+16, line['standard_price'], tnd_format)
			sheet.write(row_pos, col_pos+17, line['state'], normal)
			row_pos+=1
		
instances_xlsx('report.sale_reporting_xlsx.instances_xlsx','order.customer.analysis','order.customer.analysis')

'''column_sizes = [25, 15, 25, 15, 25, 30, 20, 30, 25, 25, 15, 15, 15, 15, 15, 15, 15, 25]
	
	def generate_xlsx_report(self, _p, _xs, data, objects, wb):
		# Initialisations
		ws = wb.add_sheet('name')
		ws.panes_frozen = True
		ws.remove_splits = True
		ws.portrait = 0  # Landscape
		ws.fit_width_to_pages = 1
		row_pos = 0
		
		# set print header/footer
		ws.header_str = self.xlsx_headers['standard']
		ws.footer_str = self.xlsx_footers['standard']
		
		c_sizes = self.column_sizes
		c_specs = [('empty%s' % i, 1, c_sizes[i], 'text', None) for i in range(0, len(c_sizes))]
		row_data = self.xlsx_row_template(c_specs, [x[0] for x in c_specs])
		row_pos = self.xlsx_write_row(ws, row_pos, row_data, set_column_size=True)
		
		c_specs = [  ('report_name', 18, 0, 'text', "Export Instances"),    ]
		row_data = self.xlsx_row_template(c_specs, [x[0] for x in c_specs])
		cell_style = xlwt.easyxf(_xs['xlsx_title'] + _xs['bold'] + _xs['bottom']+ _xs['fill_blue']+ _xs['center'])
		row_pos = self.xlsx_write_row(ws, row_pos, row_data, cell_style)
		row_pos += 1
		
		regular_cell_format = _xs['borders_black']
		regular_cell_style = xlwt.easyxf(regular_cell_format)
		regular_cell_style_decimal = xlwt.easyxf(regular_cell_format + _xs['right'], num_format_str=report_xlsx.decimal_format)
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
		row_data = self.xlsx_row_template(c_specs, [x[0] for x in c_specs])
		row_pos = self.xlsx_write_row(ws, row_pos, row_data, row_style=cell_style)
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
			row_data = self.xlsx_row_template(c_specs, [x[0] for x in c_specs])
			row_pos = self.xlsx_write_row(ws, row_pos, row_data, row_style=cell_style)
			
			row_pos += 0


instances_xlsx('report.sale_reporting_xlsx.instances_xlsx', 'stock.move', parser=instances)'''