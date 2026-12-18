# -*- coding: utf-8 -*-

import xlwt
from datetime import datetime
from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xls.utils import rowcol_to_cell
from openerp.addons.account_financial_report_webkit.report.aged_open_invoices \
    import AccountAgedOpenInvoicesWebkit
from openerp.tools.translate import _
from openerp import api
import time
# import logging
# _logger = logging.getLogger(__name__)


class aged_open_invoices_xls(report_xls):
    column_sizes = [15, 20, 15, 15, 30, 15, 20, 20, 20, 20, 20, 20, 20, 20]

    def global_initializations(self, wb, _p, xlwt, _xs, objects, data):
        # this procedure will initialise variables and Excel cell styles and
        # return them as global ones
        self.ws = wb.add_sheet(_p.report_name[:31])
        self.ws.panes_frozen = True
        self.ws.remove_splits = True
        self.ws.portrait = 0  # Landscape
        self.ws.fit_width_to_pages = 1
        self.ws.header_str = self.xls_headers['standard']
        self.ws.footer_str = self.xls_footers['standard']
        # -------------------------------------------------------
        # number of columns is 11 in case of normal report, 13 in case the
        # option currency is selected and 12 in case of the regroup by currency
        # option is checked
        group_lines = False
        # search if the regroup option is selected by browsing the accounts
        # defined in objects - see account_report_open_invoices.mako
        for acc in objects:
            if hasattr(acc, 'grouped_ledger_lines'):
                group_lines = True
        if group_lines:
            self.nbr_columns = 12
        elif _p.amount_currency(data) and not group_lines:
            self.nbr_columns = 13
        else:
            self.nbr_columns = 11
        # -------------------------------------------------------
        # cell style for report title
        self.style_font12 = xlwt.easyxf(_xs['xls_title'])
        # -------------------------------------------------------
        self.style_default = xlwt.easyxf(_xs['borders_all'])
        # -------------------------------------------------------
        self.style_default_italic = xlwt.easyxf(
            _xs['borders_all'] + _xs['italic'])
        # -------------------------------------------------------
        self.style_bold = xlwt.easyxf(_xs['bold'] + _xs['borders_all'])
        # -------------------------------------------------------
        # cell style for header titles: 'Chart of accounts' - 'Fiscal year' ...
        self.style_bold_blue_center = xlwt.easyxf(
            _xs['bold'] + _xs['fill_blue'] + _xs['borders_all'] +
            _xs['center'])
        # -------------------------------------------------------
        # cell style for header data: 'Chart of accounts' - 'Fiscal year' ...
        self.style_center = xlwt.easyxf(
            _xs['borders_all'] + _xs['wrap'] + _xs['center'])
        # -------------------------------------------------------
        # cell style for columns titles 'Date'- 'Period' - 'Entry'...
        self.style_yellow_bold = xlwt.easyxf(
            _xs['bold'] + _xs['fill'] + _xs['borders_all'])
        # -------------------------------------------------------
        # cell style for columns titles 'Date'- 'Period' - 'Entry'...
        self.style_yellow_bold_right = xlwt.easyxf(
            _xs['bold'] + _xs['fill'] + _xs['borders_all'] + _xs['right'])
        # -------------------------------------------------------
        self.style_right = xlwt.easyxf(_xs['borders_all'] + _xs['right'])
        # -------------------------------------------------------
        self.style_right_italic = xlwt.easyxf(
            _xs['borders_all'] + _xs['right'] + _xs['italic'])
        # -------------------------------------------------------
        self.style_decimal = xlwt.easyxf(
            _xs['borders_all'] + _xs['right'],
            num_format_str=report_xls.decimal_format)
        # -------------------------------------------------------
        self.style_decimal_italic = xlwt.easyxf(
            _xs['borders_all'] + _xs['right'] + _xs['italic'],
            num_format_str=report_xls.decimal_format)
        # -------------------------------------------------------
        self.style_date = xlwt.easyxf(
            _xs['borders_all'] + _xs['left'],
            num_format_str=report_xls.date_format)
        # -------------------------------------------------------
        self.style_date_italic = xlwt.easyxf(
            _xs['borders_all'] + _xs['left'] + _xs['italic'],
            num_format_str=report_xls.date_format)
        # -------------------------------------------------------
        cell_format = _xs['xls_title'] + _xs['bold'] + \
            _xs['fill'] + _xs['borders_all']
        self.style_account_title = xlwt.easyxf(cell_format)
        self.style_account_title_right = xlwt.easyxf(
            cell_format + _xs['right'])
        self.style_account_title_decimal = xlwt.easyxf(
            cell_format + _xs['right'],
            num_format_str=report_xls.decimal_format)
        # -------------------------------------------------------
        cell_format = _xs['bold']
        self.style_partner_row = xlwt.easyxf(cell_format)
        # -------------------------------------------------------
        cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
        self.style_partner_cumul = xlwt.easyxf(cell_format)
        self.style_partner_cumul_right = xlwt.easyxf(
            cell_format + _xs['right'])
        self.style_partner_cumul_decimal = xlwt.easyxf(
            cell_format + _xs['right'],
            num_format_str=report_xls.decimal_format)

    # print the first line "OPEN INVOICE REPORT - db name - Currency
    def print_title(self, _p, row_position):
        report_name = ' - '.join([_p.report_name.upper(),
                                 _p.company.partner_id.name,
                                 _p.company.currency_id.name])
        c_specs = [('report_name', self.nbr_columns, 0, 'text', report_name), ]
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_position = self.xls_write_row(
            self.ws, row_position, row_data, row_style=self.style_font12)
        return row_position

    # send an empty row to the Excel document
    def print_empty_row(self, row_position):
        c_sizes = self.column_sizes
        c_specs = [('empty%s' % i, 1, c_sizes[i], 'text', None)
                   for i in range(0, len(c_sizes))]
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_position = self.xls_write_row(
            self.ws, row_position, row_data, set_column_size=True)
        return row_position

    # Fill in the titles of the header summary tables: Chart of account -
    # Fiscal year - ...
    def print_header_titles(self, _p, data, row_position):
        c_specs = [
            ('coa', 2, 0, 'text', _('Plan comptable'),
             None, self.style_bold_blue_center),
            ('fy', 2, 0, 'text', _('Exercice'),
             None, self.style_bold_blue_center),
            ('df', 2, 0, 'text', _p.filter_form(data) == 'filter_date' and _(
                'Filtre par date') or _('Filtre par période'), None,
             self.style_bold_blue_center),
            ('cd', 1 if self.nbr_columns == 11 else 2, 0, 'text',
             _("Date d'apurement"), None, self.style_bold_blue_center),
            ('af', 2, 0, 'text', _('Filtre par compte'),
             None, self.style_bold_blue_center),
            ('tm', 3 if self.nbr_columns == 13 else 2, 0, 'text',
             _('Mouvements cibles'), None, self.style_bold_blue_center),
        ]
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_position = self.xls_write_row(
            self.ws, row_position, row_data,
            row_style=self.style_bold_blue_center)
        return row_position

    # Fill in the data of the header summary tables: Chart of account - Fiscal
    # year - ...
    def print_header_data(self, _p, data, row_position):
        c_specs = [
            ('coa', 2, 0, 'text', _p.chart_account.name,
             None, self.style_center),
            ('fy', 2, 0, 'text', _p.fiscalyear.name if _p.fiscalyear else '-',
             None, self.style_center),
        ]
        df = _('Depuis') + ': '
        if _p.filter_form(data) == 'filter_date':
            df += time.strftime('%d/%m/%Y',time.strptime(_p.start_date, "%Y-%m-%d")) if _p.start_date else u''
        else:
            df += time.strftime('%d/%m/%Y',time.strptime(_p.start_period.name, "%Y-%m-%d")) if _p.start_period else u''
        df += ' ' + _('À') + ': '
        if _p.filter_form(data) == 'filter_date':
            df += time.strftime('%d/%m/%Y',time.strptime(_p.stop_date, "%Y-%m-%d")) if _p.stop_date else u''
        else:
            df += time.strftime('%d/%m/%Y',time.strptime(_p.stop_period.name, "%Y-%m-%d")) if _p.stop_period else u''
        c_specs += [
            ('df', 2, 0, 'text', df, None, self.style_center),
            ('cd', 1 if self.nbr_columns == 11 else 2, 0, 'text', time.strftime('%d/%m/%Y',time.strptime(_p.date_until, "%Y-%m-%d")), None, self.style_center),  # clearance date
            ('af', 2, 0, 'text', _('Custom Filter')
             if _p.partner_ids else _p.display_partner_account(data), None,
             self.style_center),
            ('tm', 3 if self.nbr_columns == 13 else 2, 0, 'text',
             _p.display_target_move(data), None, self.style_center),
        ]
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_position = self.xls_write_row(
            self.ws, row_position, row_data, row_style=self.style_center)
        return row_position

    # Fill in a row with the titles of the columns for the invoice lines: Date
    # - Period - Entry -...
    def print_columns_title(self, _p, row_position, data, group_lines=False):
        c_specs = [
            ('date', 1, 0, 'text', _('Date'), None, self.style_yellow_bold),
            ('entry', 1, 0, 'text', _('Écriture'), None, self.style_yellow_bold),
            ('journal', 1, 0, 'text', _('Journal'), None, self.style_yellow_bold),
            ('region', 1, 0, 'text', _('Région'), None, self.style_yellow_bold),
            ('label', 1, 0, 'text', _('Libellé'), None, self.style_yellow_bold),
            ('rec', 1, 0, 'text', _('Let.'), None, self.style_yellow_bold),
            ('due_date', 1, 0, 'text', _("Date d'échéance"), None, self.style_yellow_bold),
            ('amount', 1, 0, 'text', _('Montant'), None, self.style_yellow_bold_right),
        ]

        cnt = 0
        for range_title in _p.ranges_titles:
            cnt += 1
            c_specs.append(('classification' + str(cnt), 1, 0, 'text', _(range_title), None, self.style_yellow_bold_right))

        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_position = self.xls_write_row(
            self.ws, row_position, row_data, row_style=self.style_yellow_bold)
        return row_position

    # Fill in a row with the code and the name of an account + the partner
    # name in case of currency regrouping
    def print_row_code_account(self, regroupmode, account, row_position,
                               partner_name):
        if regroupmode == "regroup":
            c_specs = [('acc_title', self.nbr_columns, 0, 'text',
                        ' - '.join([account.code,
                                    account.name,
                                    partner_name or _('No partner')])), ]
        else:
            c_specs = [
                ('acc_title', self.nbr_columns, 0, 'text', ' - '.
                 join([account.code, account.name])), ]
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_position = self.xls_write_row(
            self.ws, row_position, row_data, self.style_account_title)
        return row_position + 1

    def print_row_partner(self, row_position, partner_name):
        c_specs = [
            ('partner', self.nbr_columns, 0, 'text',
             partner_name or _('No partner')), ]
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_position = self.xls_write_row(
            self.ws, row_position, row_data, self.style_partner_row)
        return row_position

    # Fill in rows of invoice line
    def print_lines(self, row_position, account, line, _p, data, line_number):
        env = api.Environment(self.cr, 1, {})
        partner = env['res.partner'].browse(line.get('lpartner_id'))
        region = partner.state_id.name if partner else ''

        # Mako: <div class="act_as_row lines
        # ${line.get('is_from_previous_periods') and
        # 'open_invoice_previous_line' or ''} ${line.get('is_clearance_line')
        # and 'clearance_line' or ''}">
        if line.get('is_from_previous_periods') \
                or line.get('is_clearance_line'):
            style_line_default = self.style_default_italic
            style_line_right = self.style_right_italic
            style_line_date = self.style_date_italic
            style_line_decimal = self.style_decimal_italic
        else:
            style_line_default = self.style_default
            style_line_right = self.style_right
            style_line_date = self.style_date
            style_line_decimal = self.style_decimal
        if line.get('ldate'):
            c_specs = [('date', 1, 0, 'text', time.strftime('%d/%m/%Y',time.strptime(line['ldate'], "%Y-%m-%d")), None, style_line_date)]
        else:
            c_specs = [('date', 1, 0, 'text', None)]
        c_specs += [
            ('entry', 1, 0, 'text', line.get('move_name') or ''),
            ('journal', 1, 0, 'text', line.get('jcode') or ''),
            ('region', 1, 0, 'text', region),
            ('label', 1, 0, 'text', line.get('lname') or ''),
            ('rec', 1, 0, 'text', line.get('rec_name') or ''),
        ]
        if line.get('date_maturity'):
            c_specs += [('datedue', 1, 0, 'text', time.strftime('%d/%m/%Y',time.strptime(line['date_maturity'], "%Y-%m-%d")), None, style_line_date)]
        else:
            c_specs += [('datedue', 1, 0, 'text', None)]
        c_specs += [
            ('amount', 1, 0, 'number', line.get('balance') or 0.0, None,
             style_line_decimal),
        ]

        count = 0
        for classif in _p.ranges:
            count += 1
            c_specs.append(('classification' + str(count), 1, 0, 'number', line[classif] or 0.0, None, style_line_decimal))

        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_position = self.xls_write_row(
            self.ws, row_position, row_data, style_line_default)
        return row_position


    def print_cumul_partner(self, row_position, account, partner_id, _p, data):

        c_specs = [
            ('total_partner', 7, 0, 'text', _('Total partenaire')),
            ('total_partner_amount', 1, 0, 'number', _p['aged_open_inv'][account.id].get(partner_id, [])['balance'], None, self.style_partner_cumul_decimal),
        ]

        count = 0
        for classif in _p.ranges:
            count += 1
            c_specs.append(('classification' + str(count), 1, 0, 'number', _p['aged_open_inv'][account.id].get(partner_id, [])[classif] or 0.0, None, self.style_partner_cumul_decimal))

        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_position = self.xls_write_row(
            self.ws, row_position, row_data, self.style_partner_cumul)

        return row_position + 1


    def print_cumul_account(self, row_position, account, _p, data):

        c_specs = [
            ('total_acc', 7, 0, 'text', _('Total')),
            ('total_acc_amount', 1, 0, 'number', _p['aged_open_inv'][account.id]['balance'], None, self.style_account_title_decimal),
        ]

        count = 0
        for classif in _p.ranges:
            count += 1
            c_specs.append(('classification' + str(count), 1, 0, 'number', _p['aged_open_inv'][account.id][classif] or 0.0, None, self.style_account_title_decimal))

        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_position = self.xls_write_row(
            self.ws, row_position, row_data, self.style_account_title)

        return row_position + 1


    # export the invoice AR/AP lines
    def print_aged_lines(self, row_pos, account, _xs, xlwt, _p, data):

        if _p['aged_open_inv'][account.id] \
           and _p['partners_order'][account.id]:

            row_start_account = row_pos

            # Print account line: code - account
            row_pos = self.print_row_code_account(
                "noregroup", account, row_pos, "")
            for partner_name, p_id, p_ref, p_name \
                    in _p['partners_order'][account.id]:

                # Print partner row
                row_pos = self.print_row_partner(row_pos, partner_name)
                # Print row: Titles "Date-Period-Entry-Journal..."
                row_pos = self.print_columns_title(
                    _p, row_pos, data, group_lines=False)

                row_pos_start = row_pos
                line_number = 0
                for line in _p['aged_open_inv'][account.id].get(p_id, [])['lines']:
                    line_number += 1
                    # print aged lines
                    row_pos = self.print_lines(
                        row_pos, account, line, _p, data, line_number)
                row_pos = self.print_cumul_partner(
                    row_pos, account, p_id, _p, data)

            row_pos = self.print_cumul_account(
                row_pos, account, _p, data)

        return row_pos

    def generate_xls_report(self, _p, _xs, data, objects, wb):  # main function

        # Initializations
        self.global_initializations(wb, _p, xlwt, _xs, objects, data)
        row_pos = 0
        # Print Title
        row_pos = self.print_title(_p, row_pos)
        # Print empty row to define column sizes
        row_pos = self.print_empty_row(row_pos)
        # Print Header Table titles (Fiscal Year - Accounts Filter - Periods
        # Filter...)
        row_pos = self.print_header_titles(_p, data, row_pos)
        # Print Header Table data
        row_pos = self.print_header_data(_p, data, row_pos)
        # Freeze the line
        self.ws.set_horz_split_pos(row_pos)
        # Print empty row
        row_pos = self.print_empty_row(row_pos)

        for acc in objects:
            # call xls equivalent of "aged_open_invoices.mako"
            row_pos = self.print_aged_lines(
                row_pos, acc, _xs, xlwt, _p, data)
            row_pos += 1


aged_open_invoices_xls('report.account.account_report_aged_open_invoices_xls',
                  'account.account', parser=AccountAgedOpenInvoicesWebkit)
