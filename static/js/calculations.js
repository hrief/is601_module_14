function parseCalculationInputs(type, value) {
  const operations = ['addition', 'subtraction', 'multiplication', 'division', 'modulus'];
  if (!operations.includes(type)) {
    throw new Error('Select a valid operation.');
  }

  const operands = value.split(',').map(operand => operand.trim());
  const decimal = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i;
  const inputs = operands.map(Number);
  if (inputs.length < 2 || operands.some(operand => !decimal.test(operand)) ||
      inputs.some(input => !Number.isFinite(input))) {
    throw new Error('Enter at least two valid numbers separated by commas.');
  }
  if (type === 'division' && inputs.slice(1).includes(0)) {
    throw new Error('Division by zero is not allowed.');
  }
  if (type === 'modulus') {
    if (inputs.length !== 2) {
      throw new Error('Modulus requires exactly two numbers.');
    }
    if (inputs[1] === 0) {
      throw new Error('Modulus by zero is not allowed.');
    }
  }
  return inputs;
}

async function calculationErrorMessage(response, fallback) {
  const body = await response.json().catch(() => ({}));
  if (Array.isArray(body.detail)) {
    return body.detail.map(error => error.msg).join(' ');
  }
  return typeof body.detail === 'string' ? body.detail : fallback;
}
