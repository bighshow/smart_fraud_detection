async function fetchTransactions() {
    const userId = document.getElementById('userId').value;
    if (!userId) {
        alert('Please enter a User ID');
        return;
    }

    try {
        const response = await fetch(`http://localhost:8000/user_transactions/${userId}`);
        const transactions = await response.json();
        
        const tableBody = document.getElementById('transactionTable');
        tableBody.innerHTML = '';

        transactions.forEach(txn => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td class="px-4 py-2">${txn.transaction_id}</td>
                <td class="px-4 py-2">${userId}</td>
                <td class="px-4 py-2">${txn.amount || 'N/A'}</td>
                <td class="px-4 py-2">${txn.merchant || 'N/A'}</td>
                <td class="px-4 py-2">${txn.category || 'N/A'}</td>
                <td class="px-4 py-2">${txn.timestamp || 'N/A'}</td>
                <td class="px-4 py-2">${txn.fraud_score ? txn.fraud_score.toFixed(2) : 'N/A'}</td>
                <td class="px-4 py-2 ${txn.is_fraud ? 'fraud' : 'normal'}">
                    ${txn.is_fraud ? 'Fraud' : 'Normal'}
                </td>
            `;
            tableBody.appendChild(row);
        });
    } catch (error) {
        console.error('Error fetching transactions:', error);
        alert('Failed to fetch transactions. Please try again.');
    }
}