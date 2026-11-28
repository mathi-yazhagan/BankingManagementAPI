
from decimal import Decimal

from transactions.models import Transaction

def get_signed_amount(transaction):

    if transaction.transaction_type in [
        Transaction.TransactionType.DEPOSIT,
        Transaction.TransactionType.TRANSFER_IN,
    ]:
        return transaction.amount

    if transaction.transaction_type in [
        Transaction.TransactionType.WITHDRAWAL,
        Transaction.TransactionType.TRANSFER_OUT,
    ]:
        return -transaction.amount

    return Decimal('0.00')

def generate_account_statement(account, start_date, end_date):

    # Transactions before the selected period.
    previous_transactions = Transaction.objects.filter(
        account=account,
        created_at__date__lt=start_date,
        status=Transaction.TransactionStatus.SUCCESS
    )

    opening_balance = sum(
        (get_signed_amount(tx) for tx in previous_transactions),
        Decimal('0.00')
    )

    # Transactions within the selected period.
    transactions = Transaction.objects.filter(
        account=account,
        created_at__date__gte=start_date,
        created_at__date__lte=end_date,
        status=Transaction.TransactionStatus.SUCCESS
    ).order_by('created_at', 'id')

    running_balance = opening_balance
    statement_rows = []

    totals = {
        'deposits': Decimal('0.00'),
        'withdrawals': Decimal('0.00'),
        'transfers_received': Decimal('0.00'),
        'transfers_sent': Decimal('0.00'),
    }

    for tx in transactions:

        signed_amount = get_signed_amount(tx)
        running_balance += signed_amount

        if tx.transaction_type == Transaction.TransactionType.DEPOSIT:
            totals['deposits'] += tx.amount

        elif tx.transaction_type == Transaction.TransactionType.WITHDRAWAL:
            totals['withdrawals'] += tx.amount

        elif tx.transaction_type == Transaction.TransactionType.TRANSFER_IN:
            totals['transfers_received'] += tx.amount

        elif tx.transaction_type == Transaction.TransactionType.TRANSFER_OUT:
            totals['transfers_sent'] += tx.amount

        statement_rows.append({
            'transaction_id': tx.id,
            'date': tx.created_at,
            'reference': str(tx.reference),
            'transfer_reference': (
                str(tx.transfer_reference)
                if tx.transfer_reference else None
            ),
            'transaction_type': tx.transaction_type,
            'description': tx.description,
            'credit': signed_amount if signed_amount > 0 else Decimal('0.00'),
            'debit': -signed_amount if signed_amount < 0 else Decimal('0.00'),
            'balance_after': running_balance,
        })

    return {
        'opening_balance': opening_balance,
        'closing_balance': running_balance,
        'transaction_count': len(statement_rows),
        **totals,
        'total_credits': (
            totals['deposits'] + totals['transfers_received']
        ),
        'total_debits': (
            totals['withdrawals'] + totals['transfers_sent']
        ),
        'transactions': statement_rows,
    }