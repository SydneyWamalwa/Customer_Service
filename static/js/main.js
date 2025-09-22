/**
 * AI Customer Service Platform
 * Main JavaScript file
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Auto-dismiss alerts
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert.alert-dismissible.auto-dismiss');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Agent test query form
    const testQueryForm = document.getElementById('test-query-form');
    if (testQueryForm) {
        testQueryForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const agentId = this.dataset.agentId;
            const queryInput = document.getElementById('test-query');
            const query = queryInput.value.trim();
            
            if (!query) return;
            
            // Show loading state
            const responseContainer = document.getElementById('test-response-container');
            responseContainer.innerHTML = '<div class="text-center p-4"><div class="spinner-border text-primary" role="status"></div><p class="mt-2">Generating response...</p></div>';
            responseContainer.style.display = 'block';
            
            // Send request to API
            fetch(`/agent/${agentId}/query`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                },
                body: JSON.stringify({ query: query })
            })
            .then(response => response.json())
            .then(data => {
                // Display response
                responseContainer.innerHTML = `
                    <div class="card">
                        <div class="card-header bg-light">
                            <h5 class="mb-0">AI Response</h5>
                        </div>
                        <div class="card-body">
                            <p>${data.response}</p>
                            ${data.needs_approval ? 
                                '<div class="alert alert-info mt-3"><i class="fas fa-info-circle me-2"></i>This response requires approval before being sent to customers.</div>' : 
                                '<div class="alert alert-success mt-3"><i class="fas fa-check-circle me-2"></i>This response would be sent to customers immediately.</div>'
                            }
                        </div>
                    </div>
                `;
            })
            .catch(error => {
                console.error('Error:', error);
                responseContainer.innerHTML = `
                    <div class="alert alert-danger">
                        <i class="fas fa-exclamation-triangle me-2"></i>
                        An error occurred while generating the response. Please try again.
                    </div>
                `;
            });
        });
    }

    // Copy integration code to clipboard
    const copyCodeButtons = document.querySelectorAll('.copy-code-btn');
    copyCodeButtons.forEach(button => {
        button.addEventListener('click', function() {
            const codeElement = document.getElementById(this.dataset.target);
            const textArea = document.createElement('textarea');
            textArea.value = codeElement.textContent;
            document.body.appendChild(textArea);
            textArea.select();
            document.execCommand('copy');
            document.body.removeChild(textArea);
            
            // Show success message
            const originalText = this.innerHTML;
            this.innerHTML = '<i class="fas fa-check me-1"></i>Copied!';
            this.classList.remove('btn-outline-primary');
            this.classList.add('btn-success');
            
            setTimeout(() => {
                this.innerHTML = originalText;
                this.classList.remove('btn-success');
                this.classList.add('btn-outline-primary');
            }, 2000);
        });
    });

    // Toggle agent status confirmation
    const toggleStatusForms = document.querySelectorAll('.toggle-status-form');
    toggleStatusForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const agentName = this.dataset.agentName;
            const currentStatus = this.dataset.currentStatus;
            const newStatus = currentStatus === 'active' ? 'inactive' : 'active';
            
            if (!confirm(`Are you sure you want to change ${agentName}'s status to ${newStatus}?`)) {
                e.preventDefault();
            }
        });
    });

    // Delete confirmation for training sessions and items
    const deleteButtons = document.querySelectorAll('[data-confirm]');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            if (!confirm(this.dataset.confirm)) {
                e.preventDefault();
            }
        });
    });

    // Helper function to get CSRF token
    function getCsrfToken() {
        return document.querySelector('meta[name="csrf-token"]').getAttribute('content');
    }
});