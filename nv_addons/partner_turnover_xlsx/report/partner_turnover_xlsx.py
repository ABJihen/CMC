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

class partner_turnover(ReportXlsx):
	_description = 'Partner Turnover'
	
	def GetData(self):
		#_logger.info('self.env: %s', self.env['partner_turnover_xlsx_wizard'].data['lines'])
		return self.env['partner_turnover_xlsx_wizard'].data['lines']
	
	def generate_xlsx_report(self, cr, uid, workbook, lines, wiz):
		#datas = self.GetData()
		#_logger.info('datas: %s', datas)
		
		#_logger.info('wiz: %s', wiz)
		mv_lines=lines[0]
		#_logger.info('lines: %s', len(mv_lines))
		report_name = 'Export CA Client'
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
		sheet.set_column(0, 0, 50)
		sheet.set_column(1, 1, 25)
		sheet.set_column(2, 2, 25)
		sheet.set_column(3, 3, 25)
		sheet.set_column(4, 4, 25)
		sheet.set_column(5, 5, 25)
		row_pos=0
		col_pos=0
		sheet.write(row_pos, col_pos, _('Client'), header)
		sheet.write(row_pos, col_pos+1, _('Resident'), header)
		sheet.write(row_pos, col_pos+2, _('Total EUR'), header)
		sheet.write(row_pos, col_pos+3, _('Total TND'), header)
		sheet.write(row_pos, col_pos+4, _('Bank'), header)
		sheet.write(row_pos, col_pos+5, _('Payment Term'), header)
		row_pos+=1
		for line in mv_lines:			
			# One sheet by partner
			#_logger.info('line: %s', line)
			sheet.write(row_pos, col_pos, line['partner'], bold)
			sheet.write(row_pos, col_pos+1, line['resident'], normal)
			sheet.write(row_pos, col_pos+2, line['amount_total'], eur_format)
			sheet.write(row_pos, col_pos+3, line['cc_amount_total'], tnd_format)
			sheet.write(row_pos, col_pos+4, line['bank'], normal)
			sheet.write(row_pos, col_pos+5, line['payment'], normal)
			row_pos+=1
		
partner_turnover('report.partner_turnover_xlsx.partner_turnover_xlsx','partner.turnover.xlsx.wizard','partner.turnover.xlsx.wizard')

