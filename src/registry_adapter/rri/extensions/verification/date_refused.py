from core.capabilities.unsupported_feature import UnsupportedFeature
from core.result.result_code import ResultCode


class VerificationDateRefused(UnsupportedFeature, ValueError):
    """The date of a verification record is a valid date and time that RRI cannot be given: it is not an instant that can be stated at
    the offset the registry takes (+01:00). The message never holds the value. It is a
    ValueError too, so a stored date that cannot be stated is a record that cannot be put in the form of a request."""

    code = ResultCode.PARAMETER_VALUE_SYNTAX_ERROR
