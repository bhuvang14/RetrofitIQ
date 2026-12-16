import Ajv2020 from 'ajv/dist/2020'
import { describe, expect, it } from 'vitest'
import mockRequest from '../../contracts/simulate-mock-request.json'
import mockResponse from '../../contracts/simulate-mock-response.json'
import requestSchema from '../../contracts/simulate-request.schema.json'
import responseSchema from '../../contracts/simulate-response.schema.json'

const ajv = new Ajv2020({ strict: false })
ajv.addSchema(requestSchema)

describe('mock files match the contract', () => {
  it.each([
    ['request', requestSchema.$id, mockRequest],
    ['response', responseSchema, mockResponse],
  ])('%s', (_name, schema, data) => {
    const validate = typeof schema === 'string' ? ajv.getSchema(schema)! : ajv.compile(schema)
    expect(validate(data), JSON.stringify(validate.errors)).toBe(true)
  })
})
